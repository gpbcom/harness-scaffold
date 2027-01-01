<p align="center">
  <h1 align="center">🧱 <code>pm/notion/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  The **Notion project-management adapter**: the operations of the interface on **one Notion database**, so that the phases,
  epics and tickets of a roadmap appear as **pages of that database**, moved between its statuses, with **a token that
  only reaches the one database the person shared with the integration**.
</p>

> [!NOTE]
> **Status:** built by ticket `T4.14`, with its recorded contract suite. It is the adapter of `project-management.tool: notion`
> in `harness.yaml` ([REQ-T04-10](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md)).
> Some of its items are still marked "Proposed" in that requirement, and they are listed below where they apply.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [🔐 Permissions](#-permissions)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`NotionAdapter` implements the interface of [`ProjectToolAdapter`](../tool.py) on Notion's API. It keeps the
roadmap's items in one Notion database: each phase, epic and ticket is a page, titled with its roadmap ID. The engine
calls the same operations as for every other tool, so the commands need no branch for Notion.

Its entry point is `notion`, in the group `hscaffold.pm_tools` of the [`pyproject.toml`](../../../../../../pyproject.toml), and
the [registry](../../../registry/README.md) finds it like the other adapters. It sits in the adapter layer, imports the
engine's interfaces and models, and imports no other adapter. It delivers
[REQ-T04-10](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md), which
implements [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md).
It applies [D6](../../../../../../docs/specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md), which
names Notion among the tools the harness reaches, and it keeps the credential rules of
[REQ-T08-03](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md).

## 💼 Business logic

- **One database holds the roadmap.** The team names the database once, in `project-management.project`, and every item of
  the roadmap is a page of it ([REQ-T04-10](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md)).
- **An item is never created twice.** A page is found again by its roadmap ID, so a second run returns the existing page
  instead of making another one.
- **A card moves as the ticket does.** A ticket's state goes to the status that the column mapping gives it
  ([BR-F6-06](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)),
  and a status the database lacks is named, not guessed.
- **A claim names its account.** The assignee of a page is found from the handle of the person, and an account that cannot
  be found is reported ([REQ-T04-07](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)).
- **The shape of the database changes in two places only.** `add_relation_properties()` creates the `Parent` and `Blocked by`
  relation properties that are missing, and `ensure_labels` adds missing options to the `Labels` property. The adapter asks
  for no confirmation itself: a caller that wants one asks before it calls `add_relation_properties()`.
- **The token stays in the store.** It is read from the keyring or from the environment, and it never reaches
  `harness.yaml`, a log line or an error.

### How the roadmap is mapped onto Notion

| Roadmap item | In Notion | Notes |
| --- | --- | --- |
| The database | The id in `project-management.project` | Its schema is read once per adapter instance |
| A phase, an epic or a ticket | One page, titled with its roadmap ID | Found again by the ID at the start of the title |
| Its kind | The `Kind` select, when the database has one | A phase with no `Kind` property is kept by its ID, and the command says so |
| Its state | The `Status` property, set to the value of the mapped column | A status the database lacks raises `SEProjectToolColumnError` |
| Its epic, and its prerequisites | The `Parent` and `Blocked by` relation properties | Missing properties are reported; `add_relation_properties()` creates them, with no confirmation of its own |
| Its assignee | The first people property of the database, whatever its name | Set through `find_account` from the handle of the person |
| Its labels | The `Labels` multi-select | Missing options are added by `ensure_labels`, and nothing else in the database changes |
| A filed issue | A page whose title ends with its `[fingerprint]` | A second filing of one fingerprint returns the page already there |

### The degradations

Notion has no milestones, so `ensure_milestone` and `close_milestone` return a `Degradation` that says to keep the milestone
in the roadmap files. A database without a `Labels` property, or without the people property for assignees, degrades the
operations that need it, and the degradation names the property to add in Notion. The adapter never refuses a claim for a
missing property. The [contract suite](#-testing) checks that each of these answers is a degradation and not a crash.

### The errors

| Situation | Raised | What the person does |
| --- | --- | --- |
| Notion refuses a move the workflow does not allow | `SEProjectToolTransitionError`, naming the current and the wanted status | Move the page to one of the allowed statuses, listed in the error |
| A status of a state does not exist in the database | `SEProjectToolColumnError`, named for `doctor` | Add the status in Notion, or map the state to another status in the column mapping |
| The token is missing, or refused | `SEProjectToolUnauthorizedError` | Run `hscaffold credentials set notion` |
| Notion answers 429 | The call waits and is retried, up to `RETRIES_MAX` times, then `SEProjectToolRateLimitedError` | Run the command again later |
| Notion answers another 4xx | `SEProjectToolRefusedError`, with Notion's message | Read the message, and fix the request or the database |

The client waits for the `Retry-After` header of an answer when Notion gives one, and for one second otherwise. A wait is
never longer than 60 seconds, and each call has a timeout of 30 seconds.

## ⚙️ How it works

**Interface version 2.** The adapter implements version 2 of [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), in which every operation that calls the tool is a coroutine that the caller awaits, with no thread ([D59](../../../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)). The operations of the adapter are coroutines. They await the reader's calls and the client's `_request`, which awaits `_send_async`. The client's public methods (`database`, `query`, `page`, `create_page`, `update_page`, `set_options`, `add_relations`, `bot` and `users`) are coroutines too. `describe` and `board_url` stay synchronous, and so does the parsing of an answer and the error mapping, which send nothing.

```mermaid
flowchart LR
    Command[Engine command] --> Adapter[NotionAdapter]
    Adapter -- awaits --> Reader[NotionReader]
    Adapter -- awaits --> Client[NotionClient]
    Client --> Store[Credential store]
    Client --> Api[Notion API]
    Api --> Retry{429 or 5xx?}
    Retry -- yes --> Wait[Wait, then retry]
    Wait --> Api
    Retry -- no --> Answer[Answer or error]
```

The steps, in the order they run:

1. **Build.** [`NotionAdapter`](notion.py) is built with the project-management configuration, the column mapping, and a
   [`NotionClient`](client/client.py). The schema of the database is not read yet.
2. **Read the token.** [`NotionClient._token`](client/client.py) reads the `notion` credential from the store on each call.
   A missing or unreadable token raises `SEProjectToolUnauthorizedError`, with the command that sets it. The token is sent
   in the header of the call and never logged.
3. **Read the schema.** [`NotionReader`](reader/reader.py) reads the database once per instance. It finds the
   title, status and people properties by type, the `Kind`, `Labels`, `Parent` and `Blocked by` properties by name and type, and records which of them exist.
   The properties of the database are held as a list of `JsonEntry` models, a name and its raw value, in payload order,
   so no field holds a dictionary ([D66](../../../../../../docs/specs/06-decisions/technical/d66-a-model-s-field-is-never-a-dictionary.md)).
4. **Send the call.** Each public method of [`NotionClient`](client/client.py) makes one call to the Notion API through its
   private `_request`, which sends it with the `HttpClient` of [`http/client.py`](../../http/client.py). On a 429 or a 5xx
   answer the base client waits and tries again, up to three retries, and raises `SEProjectToolRateLimitedError` when Notion
   still answers 429. `_request` turns the answer into a plain JSON object, which the client reads into a model before it returns.
5. **Shape the pages.** `NotionReader` builds the properties of a page as `NotionProperty` models: the title with the roadmap
   ID, the `Kind` select, the `Status` property, the people and relation properties and the labels. It builds the body as
   `NotionParagraph` models. It also reads a `NotionPage` back into a `BoardItem`, finding its kind, its state, its assignee and its links.
6. **Operate.** [`NotionAdapter`](notion.py) runs the operation on the schema and the pages. `create_item` finds a page by its
   ID before it creates one. `move_item` checks that the status exists before it sets it. `link` writes the relation
   property, or degrades when the database has none. `file_issue` finds the page of a fingerprint before it files one.
7. **Degrade or fail.** An operation the database cannot do returns a `Degradation`. A tool error is raised as one of the
   `SEProjectToolError` family, and it is logged once, just before the raise.

### The operations

`NotionAdapter` (ID `notion`) implements the 21 operations of [`ProjectToolAdapter`](../tool.py), plus one of its own,
`add_relation_properties`. Its capabilities are `assignees`, `blocked-by-links`, `labels`, `parent-links` and
`transitions`. The board is one Notion database, whose id is `project-management.project`; without it every operation but
`describe` raises `SEProjectToolRefusedError`. The first operation that needs the schema reads it with
`GET /v1/databases/<id>` (written `{db}`), and `NotionReader` keeps what it finds: the first property of type `title`
(else `Name`), the first of type `status` (else a `select` named `Status`), the first `people` property, and the
properties `Kind` (select), `Labels` (multi-select), `Parent` and `Blocked by` (relations), each only when it has that
type. Every call goes to `https://api.notion.com` with the header `Notion-Version: 2022-06-28`.

| Operation | What it does | Real call | Returns | Raises or refuses |
| --- | --- | --- | --- | --- |
| `describe` | Names the adapter and its capabilities | none | `ToolDescription` | nothing |
| `check_access` | Reads the integration's bot user and the database | `GET /v1/users/me`, then `GET {db}` | `AccessCheck`. `granted` is empty, as Notion gives no scopes, and `needed` lists `read-content`, `update-content`, `insert-content` and `read-user-information` | `SEProjectToolUnauthorizedError` on a `401` or `403` |
| `ensure_project` | Reads the database; it creates none | `GET {db}` | `ProjectBoard` (id, name, url) | `SEProjectToolRefusedError` |
| `columns` | Lists the options of the status property | as `ensure_project` | `List[str]` | A `Degradation` when the database has no status property |
| `check_columns` | Names the ticket states whose column is not a status option (exact match) | as `ensure_project` | `List[TicketState]` | as `ensure_project` |
| `create_item` | Creates a page once per roadmap ID | `POST /v1/databases/<id>/query` with a title `starts_with` filter, paged; then `POST /v1/pages` with the title property `<roadmap ID>: <title>`, `Kind`, `Labels`, the backlog status when it exists, and the body as paragraph blocks (2,000 characters at most each) | `BoardItem`, the existing page when the ID is found. The milestone is ignored, as Notion has none. A phase in a database with no `Kind` property is kept by its ID | `SEProjectToolRefusedError` |
| `update_item` | Rewrites the title and the labels | `GET /v1/pages/<id>`, `PATCH /v1/pages/<id>` with the title and the union of old and new labels. The body is not rewritten | `BoardItem` | `SEProjectToolRefusedError` when the title has no roadmap ID |
| `read_item` | Reads one page | `GET /v1/pages/<id>`, and the pages its relations name, for their IDs | `BoardItem`: the column is the ticket state of the status, the assignee the first person, the links the relations | as above |
| `list_items` | Lists the database's pages | `POST /v1/databases/<id>/query`, paged with `start_cursor` | `List[BoardItem]`. A page whose title has no `P<n>`, `E<n>.<n>` or `T<n>.<nn>` ID is left out | nothing special |
| `link` | Sets a relation property | `GET /v1/pages/<from>`, then `PATCH /v1/pages/<from>` with the target added to `Parent` or `Blocked by`. A target already related changes nothing | `ItemLink`, exact | A `Degradation` when the database lacks the relation property: add it by hand, or call `add_relation_properties` |
| `move_item` | Sets the status | `GET /v1/pages/<id>`, then `PATCH /v1/pages/<id>` with the status named by the mapping | `BoardItem` | `SEProjectToolColumnError` with no mapping or when the status is not an option. `SEProjectToolTransitionError` listing the allowed statuses when Notion refuses the change |
| `close_item` | Sets the `done` status | as `move_item` | `BoardItem` | `SEProjectToolRefusedError` when the done status does not exist |
| `ensure_milestone` | Would create a milestone | none | a `Degradation`: keep the milestone in the roadmap files | always degrades |
| `close_milestone` | Would close one | none | a `Degradation` | always degrades |
| `ensure_labels` | Adds the missing options to the `Labels` property | `PATCH /v1/databases/<id>` with the old options and the new ones, then the schema is read again | `None` | A `Degradation` when the database has no `Labels` multi-select |
| `assign` | Takes a page for an account | `GET /v1/pages/<id>`, then `PATCH /v1/pages/<id>` with the people property | `BoardItem`. The same account again changes nothing | `SEProjectToolClaimedError` naming the holder. A `Degradation` when the database has no people property |
| `unassign` | Empties the people property | `PATCH /v1/pages/<id>` | `None` | A `Degradation` when it has no people property |
| `find_account` | Looks up a person by name, e-mail or the part of the e-mail before `@`, without case | `GET /v1/users`, paged with `start_cursor` | `ToolAccount`, or `None`. Bots are skipped | nothing special |
| `remove_label` | Removes a label | `GET /v1/pages/<id>`, `PATCH /v1/pages/<id>` with the labels left | `None`. A label the page does not hold changes nothing | A `Degradation` when the database has no `Labels` property |
| `file_issue` | Files a page once per fingerprint | `POST /v1/databases/<id>/query` with a title `contains` filter on `[<fingerprint>]`, then `POST /v1/pages` titled `<title> [<fingerprint>]` with the labels and the kind of issue | `FiledIssue` | `SEProjectToolRefusedError` when the answer has no page id |
| `board_url` | Gives the database address | `GET {db}` | `str` or `None` | as `ensure_project` |
| `add_relation_properties` | Adds the `Parent` and `Blocked by` relations the database lacks, each a relation to the database itself | `PATCH /v1/databases/<id>`, then the schema is read again | `List[str]` of the names added, empty when none was missing | `SEProjectToolRefusedError` |

`NotionReader` has `relation_property`, `missing_relations`, `missing_statuses`, `roadmap_id_of`, `title_of`,
`page_title`, `related_ids`, `item`, `title_value`, `properties`, `status`, `people`, `relation`, `labels` and
`paragraphs`. The builders (`title_value`, `properties`, `status`, `people`, `relation` and `labels`) return the
`NotionProperty` values of a page, `paragraphs` returns `NotionParagraph` models, and `title_of`, `related_ids` and `item`
read a `NotionPage`.

`NotionClient` has one public method per call the adapter makes, and each returns a model or nothing:

| Method | Call | Returns |
| --- | --- | --- |
| `database` | `GET /v1/databases/<id>` | `NotionDatabase` |
| `query` | `POST /v1/databases/<id>/query`, every page of results | `List[NotionPage]` |
| `page` | `GET /v1/pages/<id>` | `NotionPage` |
| `create_page` | `POST /v1/pages` | `NotionPage` |
| `update_page` | `PATCH /v1/pages/<id>` with the properties | `NotionPage` |
| `set_options` | `PATCH` the options of a multi-select property | `None` |
| `add_relations` | `PATCH` the relation properties of the database | `None` |
| `bot` | `GET /v1/users/me` | `NotionUser`, or `None` |
| `users` | `GET /v1/users`, every page of results | `Iterator[NotionUser]` |

The raw answer of Notion stays in the private `_request`, which no caller outside the client uses.

### The models of a page

The models the client and the reader read and write are in
[`model/extension/adapter/pm/notion/`](../../../../model/extension/adapter/pm/notion/), each a `PmModel` with its own grouped
exceptions, the base `SEInvalid<Model>Exception` first:

| Model | File | Holds |
| --- | --- | --- |
| `NotionDatabase` | [`database/database.py`](../../../../model/extension/adapter/pm/notion/database/database.py) | One database as the adapter reads it: its id, its name, its properties and its address |
| `NotionPage` | [`page/page.py`](../../../../model/extension/adapter/pm/notion/page/page.py) | One page, an item of the board: its id, its properties, its address and whether it is archived |
| `NotionUser` | [`user/user.py`](../../../../model/extension/adapter/pm/notion/user/user.py) | One user, the bot or a member: its id, its name, its person and its e-mail |
| `NotionProperty` | [`property/property.py`](../../../../model/extension/adapter/pm/notion/property/property.py) | One property value the adapter sets, of the kind `NotionPropertyKind` names |
| `NotionParagraph` | [`paragraph/paragraph.py`](../../../../model/extension/adapter/pm/notion/paragraph/paragraph.py) | One paragraph of a page body, cut into the chunks Notion accepts |

`NotionPropertyKind`, in [`property/enums.py`](../../../../model/extension/adapter/pm/notion/property/enums.py), lists the kinds
of property the adapter sets. The properties read from Notion are `JsonEntry` models of the engine's entry model, one per
property name ([`client.py`](client/client.py)), and the reader looks a property up by its name in that list. The JSON
sent to and read from Notion keeps its shape.

### Credentials, limits, paging and retries

| Topic | What the code does |
| --- | --- |
| Credential | An integration token, `Authorization: Bearer <token>`, from `HSCAFFOLD_NOTION_TOKEN`, then the keyring, read on each call. None found raises `SEProjectToolUnauthorizedError` |
| Timeout | 30 seconds a request |
| Paging | Database queries and the user list follow `has_more` and `next_cursor` |
| Retries | A `429` or any `5xx` is retried at most 3 times, waiting `Retry-After` when sent, else 1 second, never more than 60 seconds. Still `429`: `SEProjectToolRateLimitedError`. Still `5xx`: `SEProjectToolUnreachableError` |
| Errors | `401` and `403` are `SEProjectToolUnauthorizedError`. Any other status outside 200 to 299 is `SEProjectToolRefusedError` with Notion's `message`. An answer that is not a JSON object is `SEProjectToolUnreachableError` |

## 🕸️ Code graph

![graphify graph of pm/notion](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its labelled nodes include `NotionAdapter`, which inherits
from `ProjectToolAdapter`, `NotionClient` and `NotionReader`.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/pm/notion
```

## 📁 Structure

```text
notion/
├── __init__.py          # The package of the Notion adapter
├── notion.py            # NotionAdapter: the operations on one database, entry point notion
├── client/
│   └── client.py        # NotionClient: the calls, the token and the retries
└── reader/
    └── reader.py        # NotionReader: the schema of the database, and the properties of a page, read and written
```

## 🚀 Usage

A team sets the tool to `notion` and names its database in `harness.yaml`:

```yaml
project-management:
  tool: notion
  project: 6f1c9a2e-0000-4000-8000-00000000d001
```

The token is stored with the credentials command, which asks for it without echoing it:

```bash
hscaffold credentials set notion
```

The environment variable `HSCAFFOLD_NOTION_TOKEN` gives the token too, for a CI runner. Either way the token stays out of
`harness.yaml` and out of the logs. `check_access` and `check_columns` are the calls that `hscaffold doctor` will make
once P6 wires the adapter in: today `hscaffold doctor` checks the Git host only. `check_access` names the capabilities
the integration needs.

## 🔐 Permissions

Notion does not let a client read the capabilities of an integration, so the adapter cannot check them. The least-privilege
token is documented here, as [REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md) asks:

- **An internal integration, shared with the one database only.** Its token reaches that database and nothing else in the workspace.
- **Four capabilities:** Read content, Update content, Insert content and Read user information. They are the values of
  `NotionAdapter.NEEDED`: `read-content`, `update-content`, `insert-content` and `read-user-information`.

`check_access` returns the bot account of the token, an empty list of granted capabilities, and the four needed ones. The
capabilities are reported as needed and **not read**, because the adapter cannot read them back. Nothing is guessed. When
Notion answers 401 or 403, the client drops Notion's own message and raises `SEProjectToolUnauthorizedError` with the
cause `Notion refused the notion credential with status 403.` (or 401), and the advice `Store the notion token with
hscaffold credentials set notion.`.

## ✅ Testing

The contract suite of [`tests/contract/pm/notion/`](../../../../../../tests/contract/pm/notion/) runs the operations of the
interface against a recorded Notion API. A local stand-in server (`server/`) answers from the recordings in `recording/`:
the database, the database without its relation properties, the users, the bot, a forbidden move, a rate-limited call, a
validation error, an unknown page and an unauthorised call. The suite checks the interface version, the duplicate creation,
the links, the move through the mapping, the assignee and a second claim, the filing of an issue twice, and the
degradations.

```bash
uv run pytest tests/contract/pm/notion -n 2
```

The unit tests of the client, the schema and the pages are in [`tests/extension/adapter/pm/notion/`](../../../../../../tests/extension/adapter/pm/notion/).

## 📖 Related documentation

- [REQ-T04-10](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md): the Notion adapter.
- [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): the adapter interface.
- [REQ-T04-07](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md): the assignees of the board items.
- [REQ-T08-03](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md): no credential in a configuration file or a log.
- [REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md): the least-privilege tokens.
- [BR-F6-06](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md): the columns map to each tool's own states.
- [D6](../../../../../../docs/specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md): the project-management tools of the first release.
- [The adapters of `pm/`](../README.md): the other adapters and the lookup.

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
