<p align="center">
  <h1 align="center">🧱 <code>pm/notion/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence AGPL-3.0" src="https://img.shields.io/badge/licence-AGPL--3.0-663399">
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
- **Nothing changes the database's shape without a yes.** The two relation properties that hold the links are created only
  when the person confirms, through `add_relation_properties()`.
- **The token stays in the store.** It is read from the keyring or from the environment, and it never reaches
  `harness.yaml`, a log line or an error.

### How the roadmap is mapped onto Notion

| Roadmap item | In Notion | Notes |
| --- | --- | --- |
| The database | The id in `project-management.project` | Its schema is read once per adapter instance |
| A phase, an epic or a ticket | One page, titled with its roadmap ID | Found again by the ID at the start of the title |
| Its kind | The `Kind` select, when the database has one | A phase with no `Kind` property is kept by its ID, and the command says so |
| Its state | The `Status` property, set to the value of the mapped column | A status the database lacks raises `SEProjectToolColumnError` |
| Its epic, and its prerequisites | The `Parent` and `Blocked by` relation properties | Missing properties are reported; `add_relation_properties()` creates them after a confirmation |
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
| A status of a state does not exist in the database | `SEProjectToolColumnError`, named for `doctor` | Add the status in Notion, or map the state to another status in `harness.yaml` |
| The token is missing, or refused | `SEProjectToolUnauthorizedError` | Run `hscaffold credentials set notion` |
| Notion answers 429 | The call waits and is retried, up to `RETRIES_MAX` times, then `SEProjectToolRateLimitedError` | Run the command again later |
| Notion answers another 4xx | `SEProjectToolRefusedError`, with Notion's message | Read the message, and fix the request or the database |

The client waits for the `Retry-After` header of an answer when Notion gives one, and for one second otherwise. A wait is
never longer than 60 seconds, and each call has a timeout of 30 seconds.

## ⚙️ How it works

```mermaid
flowchart LR
    Command[Engine command] --> Adapter[NotionAdapter]
    Adapter --> Schema[NotionDatabase]
    Adapter --> Pages[NotionPage]
    Adapter --> Client[NotionClient]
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
3. **Read the schema.** [`NotionDatabase`](reader/database/database.py) reads the database once per instance. It finds the
   `Status`, `Kind`, `Labels`, `Parent` and `Blocked by` properties by name and by type, and records which of them exist.
4. **Send the call.** [`NotionClient.request`](client/client.py) sends one call to the Notion API. On a 429 or a 5xx answer
   it waits and tries again, up to three retries, and raises `SEProjectToolRateLimitedError` when Notion still answers 429.
5. **Shape the pages.** [`NotionPage`](reader/reader.py) builds the properties of a page: the title with the roadmap ID, the
   `Kind` select, the `Status` property, the people and relation properties, the labels and the body as paragraphs. It also
   reads a page back into a `BoardItem`, finding its kind, its state, its assignee and its links.
6. **Operate.** [`NotionAdapter`](notion.py) runs the operation on the schema and the pages. `create_item` finds a page by its
   ID before it creates one. `move_item` checks that the status exists before it sets it. `link` writes the relation
   property, or degrades when the database has none. `file_issue` finds the page of a fingerprint before it files one.
7. **Degrade or fail.** An operation the database cannot do returns a `Degradation`. A tool error is raised as one of the
   `SEProjectToolError` family, and it is logged once, just before the raise.

## 🕸️ Code graph

![graphify graph of pm/notion](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected node is `NotionAdapter` (46 edges), which inherits
from `ProjectToolAdapter`; the [graph report](.graphify/GRAPH_REPORT.md) lists its communities.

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
    ├── reader.py        # NotionPage: the properties of a page, read and written
    └── database/
        └── database.py  # NotionDatabase: the schema of the database and its properties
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

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · AGPL-3.0</sub></p>
