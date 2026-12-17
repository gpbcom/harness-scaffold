<p align="center">
  <h1 align="center">🦊 <code>gitlab/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="GitLab issues and boards" src="https://img.shields.io/badge/GitLab-issues%20%2B%20boards-FC6D26?logo=gitlab&logoColor=white">
  <img alt="Status: to come" src="https://img.shields.io/badge/status-to%20come-lightgrey">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The GitLab issues and boards adapter</b> will put a project's <b>board</b> on GitLab: one <b>issue</b> per phase,
  epic and ticket, moved between <b>scoped labels</b> as the ticket progresses. It will share the GitLab token of the
  Git host adapter. <b>It is not built yet</b>: this folder holds its package file and nothing else.
</p>

> [!NOTE]
> **Status: to come.** No class, no entry point and no test exist for this adapter. It is the ticket **T4.11**, in the
> sprint S13 of
> [phase P4](../../../../../../docs/specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md).
> Everything below the overview describes what the specifications require, not what the code does.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The folder sits in [`adapter/pm/`](../README.md), the project-management tools, under
[`adapter/`](../../README.md). When it is built, `GitLabIssueAdapter` (the name is not fixed yet) will subclass
`ProjectToolAdapter` of [`tool.py`](../tool.py) and implement its 21 operations, from `describe` to `board_url`, on the
GitLab REST API, for gitlab.com and a self-managed instance. Its HTTP client will subclass `ProjectToolClient` of
[`http/pm.py`](../../http/pm.py), so it will read its token, retry a rate limit and map every failure to the
`SEProjectToolError` family as the other adapters do.

| Delivers, when built | Specification | Ticket |
| --- | --- | --- |
| The GitLab issues and boards adapter, passing the contract suite against a recorded GitLab API on three systems | [REQ-T04-04](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md) | T4.11 |
| The operations every project-management tool answers | [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), [REQ-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md) | T4.11 |
| The six ticket states mapped to the board's lists | [REQ-T04-05](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md), [BR-F6-06](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md) | T4.11 |
| The assignee of a card, so a claim shows on the board | [REQ-T04-07](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) | T6.09, in `assignee/` of this folder |

What exists today that this adapter will lean on:

- `gitlab` is already a value of `ProjectManagementTool`, the enum that validates `project-management.tool` in
  `harness.yaml`, and of `CredentialName`. So a configuration that names it is accepted, but
  [`pyproject.toml`](../../../../../../pyproject.toml) registers no `gitlab` entry in the `hscaffold.pm_tools` group.
  `AdapterLookup.project_tool` therefore ends in `SERegistryUnknownNameError`, because the registry finds no package
  that installed the name.
- The [GitLab Git host adapter](../../git/gitlab/README.md) already reads the same `gitlab` credential, which is why
  REQ-T04-04 asks both adapters to share one token entry, with the scopes the two need together documented
  ([REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).

## 💼 Business logic

What REQ-T04-04 requires, in business terms:

- **A GitLab team keeps its board where its code is** ([D6](../../../../../../docs/specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md)),
  without a second tool to pay for.
- **One token for both adapters.** The Git host adapter and this one read the same credential entry, so the count of
  credentials a team manages stays down.
- **One item per phase, epic and ticket, never twice.** Creating the board twice makes no duplicate: an item whose title
  starts with the same roadmap ID is returned, not created again
  ([BR-F6-05](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md),
  [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)).
- **A move replaces the column.** The scoped label of the new column replaces the old one (for example `status::running`),
  and a ticket in Done is closed.
- **A missing parent link is reported, not hidden.** On an instance without epics, the closest link the instance has is
  used and the engine says so ([UC-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)).
- **A label missing on the project is created once**, when it is first needed.

## ⚙️ How it works

Nothing runs yet. The design the specifications give is the one of the other adapters of `pm/`:

```mermaid
flowchart LR
    cfg[harness.yaml: project-management.tool, site, project] --> lookup[AdapterLookup.project_tool]
    lookup --> reg[Registry, group hscaffold.pm_tools]
    reg -. no gitlab entry yet .-> miss[SERegistryUnknownNameError]
    reg -. "when T4.11 is built" .-> adapter[GitLab issues adapter]
    adapter -. subclasses .-> iface[ProjectToolAdapter]
    adapter -. calls .-> client[GitLab client on ProjectToolClient]
    client -.-> api[GitLab REST API, token of the gitlab credential]
```

What T4.11 will build, in the order it will run:

1. **A class on the interface.** It sets `ID` and `DISPLAY_NAME`, declares its `PmCapability` set, and implements the 21
   operations of `ProjectToolAdapter.OPERATIONS`. An operation GitLab cannot do returns a `Degradation`, and a failure
   raises an `SEProjectToolError`.
2. **A client.** It points at `project-management.site` and `project-management.project` (the project path) and reads the
   `gitlab` token from the credential store at its first call.
3. **A board from labels.** Issues carry the labels and links, a milestone per phase, and a board whose lists follow the
   mapped columns.
4. **Registration.** A `gitlab = "..."` line in the `hscaffold.pm_tools` group of `pyproject.toml`, so the registry lists it
   and checks it against `ProjectToolAdapter.CONTRACT`.
5. **The contract suite.** T4.11 plans `tests/contract/pm/gitlab/`, which would replay a recorded GitLab API. That folder does not exist yet:
   `tests/contract/pm/` holds the suites of the other adapters.
6. **The assignee.** T6.09 adds `assignee/` here, so a claimed ticket shows its owner on the card.

## 🕸️ Code graph

![graphify graph of this folder](.graphify/graph.svg)

The graph is empty: this folder holds only its empty package file, so graphify finds no class to draw.

## 📁 Structure

```text
gitlab/
├── .graphify/       # The graph of this folder, which holds one node: the package
├── README.md        # This page
└── __init__.py      # The package, with no code of its own
```

When T4.11 lands it will add the adapter module, a `client/` folder and, with T6.09, an `assignee/` folder, as the other
adapters of [`pm/`](../README.md) are laid out.

## 📖 Related documentation

- [REQ-T04-04, GitLab issues and boards](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md)
  and [I-T04-01, the project-management adapter interface](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md).
- [T4 Project-management adapters](../../../../../../docs/specs/03-technical/t04-project-management-adapters/README.md) and
  [phase P4](../../../../../../docs/specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md).
- [The project-management adapters](../README.md) and [the GitLab Git host adapter](../../git/gitlab/README.md).

<p align="center"><sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
