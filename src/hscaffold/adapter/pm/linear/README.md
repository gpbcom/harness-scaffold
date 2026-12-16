<p align="center">
  <h1 align="center">🟣 <code>pm/linear/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence AGPL-3.0" src="https://img.shields.io/badge/licence-AGPL--3.0-663399">
</p>

<p align="center">
  The **Linear project-management adapter**: it puts the **roadmap on a Linear team**, one issue per phase, epic and
  ticket, with their **links** and **workflow states**, using only the **standard library** to call Linear's
  **GraphQL API**.
</p>

> [!NOTE]
> **Status:** built by ticket `T4.12`, with its tests. It is the adapter of `project-management.tool: linear` in
> `harness.yaml` ([REQ-T04-08](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md)).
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

``LinearAdapter`` implements the interface of [`ProjectToolAdapter`](../project_tool.py) on Linear. A team on Linear
can keep its board there, and the harness moves the cards as the tickets progress, without a team having to leave Linear
for the harness. The adapter sits in the adapter layer, imports the engine's models, and imports no other adapter.

Its entry point is ``linear``, in the group ``hscaffold.pm_tools`` of the [`pyproject.toml`](../../../../../pyproject.toml),
and the [registry](../../../registry/README.md) finds it like every other adapter. It delivers
[REQ-T04-08](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md),
on the interface of [I-T04-01](../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md),
and it reads and writes the board items of [E-F6-01](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md).

## 💼 Business logic

- **The roadmap is on the board.** The board is created from the roadmap: one item per phase, epic and ticket, titled with
  its roadmap ID, as [UC-F6-01](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) asks.
  An item whose title starts with the same ID is returned and never created twice (Proposed in REQ-T04-08).
- **The structure of the roadmap is visible.** The epic is the parent issue of its tickets, and each prerequisite is a
  "blocks" relation (Proposed: to be confirmed against Linear's API before the build).
- **A phase is a project, or a label.** A phase becomes a Linear project when the workspace has that feature, and a
  label otherwise. When Linear refuses the project, ``ensure_milestone`` returns a ``Degradation`` and the phase is kept as
  a label (Proposed).
- **The card moves with the ticket.** A move sets the workflow state of the team that carries the name of the column in
  `project-management.columns`, as [UC-F6-02](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)
  describes. A state the team lacks is reported, never guessed ([BR-F6-06](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)).
- **People are found in the workspace.** An assignee is looked up among the active users of the workspace, by the handle
  in `team.people` ([REQ-T04-07](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)).
  An account that cannot be found is logged as a warning, and no account is returned.
- **Nothing is filed twice.** A filed issue carries the fingerprint of its finding, and the same fingerprint is kept once.

## ⚙️ How it works

```mermaid
flowchart LR
    Command[Engine command] --> Adapter[LinearAdapter]
    Adapter --> Reader[LinearIssueReader]
    Adapter --> Client[LinearGraphqlClient]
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
   the URL key of the organisation. The states are checked against `project-management.columns` by ``check_columns``.
3. **Send GraphQL.** [`LinearGraphqlClient`](graphql/client.py) reads the token from the store at its first call, and
   sends each document to ``https://api.linear.app/graphql`` with the standard library. A rate limit (HTTP 429, or the
   ``RATELIMITED`` code) waits ``RETRY_WAIT_S`` and retries, at most ``RETRY_COUNT`` times, then raises
   ``SEProjectToolRateLimitedError``.
4. **Read the items.** [`LinearIssueReader`](issue/reader.py) turns each Linear issue into a ``BoardItem``, with its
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

The errors are those of [I-T04-01](../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md).

## 🔐 Permissions and the token

The credential is named ``linear`` ([REQ-T08-05](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).
It is stored with the command below, or read from the environment variable ``HSCAFFOLD_LINEAR_TOKEN``. It is **never** written
in `harness.yaml`:

```bash
hscaffold credentials set linear
```

Two kinds of token are accepted:

| Token | How it is sent | Scopes |
| --- | --- | --- |
| A personal API key, starting with ``lin_api_`` | As it is, in the ``Authorization`` header | ``read`` and ``write`` |
| An OAuth token | As ``Bearer <token>`` | ``read`` and ``write`` |

- **``read``** lists the team, its states and labels, the projects and the issues, and looks up the users of the workspace
  for the handles of ``team.people``.
- **``write``** creates the issues, the labels and the projects of a phase, sets their parent and blocking links, moves
  their states, and changes their assignee.

The adapter never sends the assignee with an update, a move or a close. The token stays in the client: it appears in
no return value, no log line and no error message.

## 🕸️ Code graph

![graphify graph of pm/linear](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected node is ``LinearAdapter`` (42 edges),
then ``LinearGraphqlClient`` and ``LinearIssueReader`` (13 edges each); the [graph report](.graphify/GRAPH_REPORT.md)
lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/adapter/pm/linear
```

## 📁 Structure

```text
linear/
├── __init__.py                 # The package of the Linear adapter
├── linear.py                   # LinearAdapter: the adapter, entry point linear
├── graphql/                    # The GraphQL client and its queries
│   ├── __init__.py             # The package of the GraphQL client
│   ├── client.py               # LinearGraphqlClient: sends the documents, retries rate limits
│   └── query.py                # LinearQuery: the GraphQL documents
└── issue/                      # The issues read as board items
    ├── __init__.py             # The package of the issue reader
    └── reader.py               # LinearIssueReader: a Linear issue as a BoardItem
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

The adapter's ``check_access`` returns the account of the token with the permissions granted and the two needed above, and
``check_columns`` names each state of ``project-management.columns`` that the workflow lacks
([REQ-T04-05](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)).
``hscaffold doctor`` does not call the project-management adapter yet: it is wired to these two checks in P6, and only then
will it show their result.

## 🔧 Configuration

| Key | Value | Meaning |
| --- | --- | --- |
| ``project-management.tool`` | ``linear`` | Selects this adapter |
| ``project-management.project`` | the team key, such as ``ENG`` (Proposed) | The Linear team that carries the board |
| ``project-management.columns`` | the column names | Each column names a workflow state of the team ([REQ-T04-05](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)) |
| ``team.people`` | the handles of the people | Looked up among the users of the workspace when an item is assigned |

The token is the only secret, and it lives in the credential store, under the name ``linear``. See the
[credential store](../../../credential/README.md) and the [configuration](../../../../model/config/README.md).

## ✅ Testing

The contract suite runs against a recorded Linear API, so it needs no network connection. It runs on Windows, macOS and
Linux:

```bash
uv run pytest tests/contract/pm/linear tests/adapter/pm/linear -n 2
```

The contract suite includes a workflow that forbids a move, so that the ``SEProjectToolTransitionError`` of [REQ-T04-08](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md) is tested.

## 📖 Related documentation

- [REQ-T04-08](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md): the Linear adapter (the "Proposed" items are not yet confirmed).
- [REQ-T04-07](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md): assignees of the board items.
- [REQ-T04-05](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md): columns mapped in `harness.yaml`.
- [REQ-T08-05](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md): least-privilege tokens per adapter.
- [I-T04-01](../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): the adapter interface.
- [BR-F6-06](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md): columns map to each tool's own states.
- [The adapters of `pm/`](../README.md): the other adapters and the lookup.

<p align="center"><sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · AGPL-3.0</sub></p>
