<p align="center">
  <h1 align="center">📋 <code>board/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Status: to come" src="https://img.shields.io/badge/status-to%20come-lightgrey">
  <img alt="Phase P6" src="https://img.shields.io/badge/roadmap-P6-6f42c1">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The board module</b> will keep the <b>roadmap on the team's project-management tool</b> in step with the tickets,
  publish branches with <b>automerge pull requests</b>, give each branch its <b>verdict</b>, and <b>release</b> a version.
  <b>It is not built yet</b>: this folder holds its package file only.
</p>

> [!NOTE]
> **Status: to come, in phase [P6](../../../../docs/specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md).**
> The tickets T6.01 to T6.07, T6.12 and T6.14 fill this folder, in the sprints S17 and S18. No `board`, `release` or
> `claim` command exists in the [command line](../../command/README.md). What the adapters this module will call can do
> today is listed in the overview. Everything else describes what the specifications and the roadmap say.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`board/` is one of the eight [modules](../README.md), the feature of
[F6 Board, GitFlow and release](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/README.md). It will sit
in the `module/` layer: it may use [`engine/`](../../engine/README.md), [`extension/`](../../extension/README.md),
[`core/`](../../core/README.md) and [`model/`](../../model/README.md), and only [`command/`](../../command/README.md)
will call it. It will never name a tool: it will reach the Git host and the project-management tool through the
interfaces `GitHostAdapter` ([`host.py`](../../extension/adapter/git/host.py)) and `ProjectToolAdapter`
([`tool.py`](../../extension/adapter/pm/tool.py)), which `AdapterLookup` builds from `harness.yaml`.

### What the roadmap will deliver

The planned paths are those of the roadmap, and each ticket's plan may name them differently.

| Ticket | Delivers | Planned place under `src/hscaffold/` | Specification |
| --- | --- | --- | --- |
| T6.01 | `hscaffold board create`: one board item per phase, epic and ticket, linked parent to child, in the mapped columns, never twice | `module/board/board/`, `command/board/create.py` | [UC-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), [BR-F6-05](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md) |
| T6.02 | The six ticket states mapped to columns, and the moves the ticket commands make at each step | `module/board/column/`, `module/board/move/`, `module/ticket/run/` | [UC-F6-02](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md), [FL-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md), [BR-F6-06](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md) |
| T6.03 | `hscaffold board`: the board in the terminal, with each ticket's worktree and pull request, and a plain form for CI | `module/board/view/`, `core/terminal/output/view/board/`, `command/board/show.py` | [UC-F6-03](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md), [S-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md) |
| T6.04 | Publish a branch with its automerge pull request (the command name `board publish` is Proposed) | `module/board/publication/`, `command/board/publish.py` | [UC-F6-04](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md), [BR-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) |
| T6.05 | One verdict per branch (live, merged, abandoned or to keep, names Proposed), and `prune` after a backup bundle | `module/board/branch/`, `command/board/branches.py` | [UC-F6-05](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [E-F6-02](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md), [BR-F6-04](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md) |
| T6.06 | `hscaffold release <version>`: the host's release workflow, with the changelog and notes written on `release/<version>` | `module/board/release/`, `command/release.py` | [UC-F6-06](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md), [FL-F6-02](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md), [BR-F6-03](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md) |
| T6.07 | The customer issue forms of each host, and the approval label on an issue an agent creates | `module/board/issue/` | [UC-F6-07](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md) |
| T6.09 | A person claims a ticket, and the claim shows on the card | `module/board/claim/`, `command/claim.py` | [UC-F9-03](../../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), [REQ-T04-07](../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) |
| T6.12 | Everyone's work in progress: each person, their claimed tickets and pull requests | `module/board/work/in/progress/` | [UC-F9-07](../../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md), [S-F9-01](../../../../docs/specs/02-functional/f09-team-collaboration/README.md) |
| T6.14 | A card move also recomputes the tickets blocked by the moved one, paced under the tracker's write limits | `module/board/move/` | [BR-F6-07](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md) |

The other tickets of P6 land in other folders: T6.08, T6.10, T6.11 (people, start rule and approvals) in `core/config/`,
`module/ticket/` and the adapters, T6.13 (a skill per command) in `engine/managed/`, T6.15 in `module/rule/`, and T6.16 (the
rebase of open pull requests) in the Git adapters' templates.

### What the adapters already give it

| Need | Built today | Where |
| --- | --- | --- |
| Create items, link them, move them between columns, close them | `create_item`, `link`, `move_item`, `close_item`, `columns`, `check_columns` of the 21 operations of `ProjectToolAdapter`, on seven registered adapters, the "no tool" one included | [`adapter/pm/`](../../extension/adapter/pm/README.md) |
| Claim a card | `assign`, `unassign` and `find_account` of the same interface | [`adapter/pm/tool.py`](../../extension/adapter/pm/tool.py) |
| Open a pull request once, label it, turn automerge on | `open_pull_request`, `ensure_label`, `label_pull_request`, `enable_automerge` of `GitHostAdapter`, which also guards the long-lived branches | [`adapter/git/`](../../extension/adapter/git/README.md) |
| Branch verdicts | `list_branches`, `find_pull_request` and `list_pull_requests` | [`adapter/git/host.py`](../../extension/adapter/git/host.py) |
| Release and issue forms | `create_release` and `start_workflow` (reserved to a person), `issue_form_files`, `create_issue` | [`adapter/git/host.py`](../../extension/adapter/git/host.py) |

## 💼 Business logic

| Rule | Why it matters | Source |
| --- | --- | --- |
| Long-lived branches change only through pull requests | `develop` and the main branch are never pushed to by hand or by an agent | [BR-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) |
| Moving a card never changes a tracked file | The board can move at any time without dirtying a ticket's commit | [BR-F6-02](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md) |
| A release reaches the main branch by itself | No release commit or merge is made by hand | [BR-F6-03](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md) |
| A branch is deleted only after a backup | A pruned branch can always be recovered | [BR-F6-04](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md) |
| One board item per phase, epic and ticket | Creating the board twice makes no duplicate | [BR-F6-05](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md) |
| Columns map to each tool's own states | The same six ticket states fit GitHub Projects, Jira, GitLab and the rest | [BR-F6-06](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md) |
| A card move updates the tickets that waited on it | A ticket blocked by a finished one becomes ready at once | [BR-F6-07](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md) |
| Several people work on one project | Claims, approvals by named roles and everyone's work in progress | [D27](../../../../docs/specs/06-decisions/product/d27-several-people-work-with-the-tool.md) |

## ⚙️ How it works

Nothing runs yet. The module will be the code behind the board commands, with the ticket commands calling its moves:

```mermaid
flowchart LR
    cmd[board, release and claim commands, P6] --> mod[module/board]
    tick[module/ticket commands, P5] -->|a move at each step, T6.02| mod
    mod --> look[AdapterLookup]
    look --> pm[ProjectToolAdapter: items, columns, claims]
    look --> git[GitHostAdapter: pull requests, branches, release]
    pm --> tool[(GitHub Projects, Jira, Linear, Trello, Notion, Shortcut, none; GitLab to come)]
    git --> host[(GitHub, GitLab, Bitbucket, plain Git)]
```

1. **Create.** `board create` reads the roadmap's files, and asks the project-management adapter for one item per phase,
   epic and ticket, then the links, the labels and the milestones. An item whose title starts with the same roadmap ID is
   returned, not created again.
2. **Move.** A ticket command asks the module to move a card at each step. A failed move is kept pending and a later sync
   repairs it, as the adapter interface says.
3. **Publish.** The module pushes the branch, opens its pull request once and labels it for automerge, through the Git host
   adapter. On plain Git it reports that there is no pull request, and says how to merge by hand.
4. **Verdict and prune.** Each branch gets one verdict. Only a live one is rebased onto the base branch, and `prune` deletes
   the others after a backup bundle.
5. **Release.** The module starts the host's release workflow, a reserved operation that only a person may run.

## 🕸️ Code graph

![graphify graph of this folder](.graphify/graph.svg)

The graph is empty: this folder holds only its empty package file, so graphify finds no class to draw.

## 📁 Structure

```text
board/
├── .graphify/       # The graph of this folder, which holds one node: the package
├── README.md        # This page
└── __init__.py      # The package, with no code of its own
```

## 📖 Related documentation

- [P6, board, GitFlow and release](../../../../docs/specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md) and
  [F6, board, GitFlow and release](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/README.md).
- [I-T04-01, the project-management adapter interface](../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
  and [I-T03-01, the Git host adapter interface](../../../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md).
- [The modules](../README.md), [the ticket module](../ticket/README.md) and
  [the repository layout](../../../../docs/specs/03-technical/repository-layout.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
