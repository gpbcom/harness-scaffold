<p align="center">
  <h1 align="center">📋 <code>board/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Status: partly built" src="https://img.shields.io/badge/status-partly%20built-yellow">
  <img alt="Phase P6" src="https://img.shields.io/badge/roadmap-P6-6f42c1">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The board module</b> gives each branch of the repository its <b>verdict</b>, and <b>prunes</b> the merged and abandoned
  ones after a <b>backup bundle</b>, so that a deleted branch can always be restored. It also <b>publishes</b> a branch
  with its automerge pull request. The roadmap on the team's project-management tool and the work in progress come later
  in P6.
</p>

> [!NOTE]
> **Status: partly built, in phase [P6](../../../../docs/specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md).**
> T6.05 builds the branch verdicts (`hscaffold board branches`) and the prune (`hscaffold board prune`), T6.06
> builds the release (`hscaffold release`), T6.01 builds the creation of the board (`hscaffold board create`, and its `refresh`), and
> T6.03 builds the board in the terminal (`hscaffold board`), the flow [`view/`](view/), and
> T6.07 builds the customer issue forms and the approval label of an agent's issue, with the models of
> [`model/module/board/`](../../model/module/board/README.md), and T6.09 builds the claims of a ticket, the flow
> [`claim/`](claim/) (take, hand over, release and release when idle), which the [`claim` command](../../command/claim.py) calls as `hscaffold claim take|handover|release|idle`, and T6.04 builds the publication of a branch with its automerge pull request, `hscaffold board publish`, in the folder [`publication/`](publication/). T6.14 builds the waiting moves of a card, in [`move/waiting/`](move/waiting/waiting.py) and [`move/pace/`](move/pace/pace.py), and `hscaffold board sync [--dry-run]`, in [`sync/`](sync/sync.py), which the [`sync` command](../../command/board/sync/sync.py) calls. T6.12 builds who works on what, `hscaffold board --team`, in [`activity/`](activity/activity.py). T6.02 builds the columns of the ticket states and the card moves of a ticket, which the ticket commands
> call once T5.24 is released, and the other tickets of P6 (the work in progress) are still to come, in the sprints S17 and S18. What the adapters
> those tickets will call can do today is listed in the overview.
> The pull request watch, `hscaffold board watch` and `hscaffold board babysit` (UC-F6-08), reads the open pull requests
> and runs the babysitting round, in the folder [`watch/`](watch/watch.py). Its models are in
> [`model/module/board/watch/`](../../model/module/board/watch/).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
  - [How a card moves](#how-a-card-moves)
  - [How the board is shown](#how-the-board-is-shown)
  - [How the team screen is built](#how-the-team-screen-is-built)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🧪 Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`board/` is one of the eight [modules](../README.md), the feature of
[F6 Board, GitFlow and release](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/README.md). It sits in
the `module/` layer: it uses [`engine/`](../../engine/README.md), [`extension/`](../../extension/README.md),
[`core/`](../../core/README.md) and [`model/`](../../model/README.md), and [`command/`](../../command/README.md) calls it.
It never names a tool: it reaches the Git host through `GitHostAdapter` ([`host.py`](../../extension/adapter/git/host.py)),
which `AdapterLookup` builds from `harness.yaml`, and reads the local repository through `BranchRepository`. The
project-management interface `ProjectToolAdapter` ([`tool.py`](../../extension/adapter/pm/tool.py)) is awaited the same
way.

The host calls are awaited. The publication of a branch, the branch verdicts, the prune, the release, the view link and
the filing of an issue are coroutines that the flow awaits on the host adapter's coroutine methods, with no thread in
between, so that the host's HTTP client runs on the event loop of the command (`asyncio.run`). A claim of a ticket
awaits the host for the verified account.

The board flows that reach the project tool await its coroutines too, with no `asyncio.to_thread`: board creation
(`BoardCreation.create`, run once by `hscaffold board create` through `asyncio.run`), the claims (`TicketClaim`,
`ClaimItem` and `release_idle`, run by `hscaffold claim idle`), the columns (`BoardColumn.missing`), the issues
(`IssueApproval.remove`, `CustomerIssueFiling.file`), the moves (`BoardMove.step` and `move`, `BoardClosing.close`,
`ParentMove.follow`, `PendingReplay.replay`, `WaitingMove.unblock`), the sync (`BoardSync.sync`, `CardAlignment.align`)
and the view (`BoardView._synced`). The cache, the order of the moves, the write pacing, the degradations, the console
lines and the exit codes are unchanged (D47). The rule of the tool's interface is
[I-T04-01](../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md),
and the criteria 7 and 8 of [REQ-T01-10](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md)
hold for it.

### What is built: the branch verdicts, the prune, the release and the board creation

| Ticket | Built | Where | Specification |
| --- | --- | --- | --- |
| T9.65 | The artefacts of a release: the version steps of the packs, one build step per package, image, binary and archive, the `.tar.gz` and `.zip` archives with the same bytes everywhere, the versioned outputs of a binary, the version check and `sha256sums.txt` | [`release/artefact/`](release/artefact/) | [REQ-T02-07](../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md), [BR-F6-11](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md), [UC-F6-11](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md) |
| T6.01 | `hscaffold board create [--dry-run]`: one board item per phase, epic and ticket, linked parent to child, recorded in `.hscaffold/board.json` as each is made, so that a second run creates nothing twice | [`board/`](board/), [`board/file/`](board/file/file.py), [`board/outline/`](board/outline/outline.py), [`board/creation/`](board/creation/creation.py), [`board/exception/`](board/exception/board_creation_errors.py), [`command/board/create.py`](../../command/board/create.py) | [UC-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), [BR-F6-05](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [E-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) |
| T6.06 | `hscaffold release [<version>]`: the release on the host's workflow, or the files written here with `--local`, with the changelog and the notes on `release/<version>` | [`release/`](release/), [`command/board/release.py`](../../command/board/release.py) | [UC-F6-06](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md), [FL-F6-02](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md), [E-F6-03](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md), [BR-F6-03](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md) |
| T6.05 | One verdict per branch, local and on the host, and `prune` after a backup bundle | [`branch/`](branch/), [`flow.py`](flow.py), [`command/board/branches.py`](../../command/board/branches.py) | [UC-F6-05](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [E-F6-02](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md), [BR-F6-04](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md) |
| T6.09 | The claims of a ticket: a person claims it with a verified account, hands it over, releases it, or releases the claims left idle (the flow `TicketClaim`, called by the [`claim` command](../../command/claim.py)) | [`claim/`](claim/) | [UC-F9-03](../../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), [UC-F9-06](../../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md), [E-F9-03](../../../../docs/specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md), [BR-F9-01](../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), [BR-F9-07](../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md) |
| T6.07 | The customer issue forms of each host, the issue an agent files with its approval label, and the refusal of the label's removal to an agent | [`issue/`](issue/), [`issue/form/`](issue/form/form.py), [`issue/filing/`](issue/filing/filing.py), [`issue/approval/`](issue/approval/approval.py), [`issue/exception/`](issue/exception/issue_errors.py) | [UC-F6-07](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md), [BR-F6-05](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [REQ-T08-04](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) |
| T6.04 | `hscaffold board publish [--title] [--body-file]`: the current branch is pushed and its pull request, with the automerge label and setting, is opened to its GitFlow base, or the open one is labelled. On plain Git only the push is done, and the missing pull request is reported | [`publication/`](publication/), [`publication/publication.py`](publication/publication.py), [`publication/branch/`](publication/branch/branch.py), [`publication/exception/`](publication/exception/publication_errors.py), [`command/board/publish.py`](../../command/board/publish.py) | [UC-F6-04](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md), [BR-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) |

### What the roadmap will deliver

The planned paths are those of the roadmap, and each ticket's plan may name them differently.

| Ticket | Delivers | Planned place under `src/hscaffold/` | Specification |
| --- | --- | --- | --- |
| T6.02 | The six ticket states mapped to columns, the first column of a new item, the local cache of the board, and the moves the ticket commands make at each step | `module/board/column/`, `module/board/move/`, `module/ticket/run/` | [UC-F6-02](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md), [FL-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md), [BR-F6-06](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md) |
| T6.03 | `hscaffold board`: the board in the terminal, with each ticket's worktree and pull request, and a plain form for CI | `module/board/view/`, `core/terminal/output/view/board/`, `command/board/show.py` | [UC-F6-03](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md), [S-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md) |
| T6.12 | Everyone's work in progress: each person, their claimed tickets and pull requests | `module/board/activity/` | [UC-F9-07](../../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md), [S-F9-01](../../../../docs/specs/02-functional/f09-team-collaboration/README.md) |

The other tickets of P6 land in other folders: T6.08, T6.10, T6.11 (people, start rule and approvals) in `core/config/`,
`module/ticket/` and the adapters, T6.13 (a skill per command) in `engine/managed/`, T6.15 in `module/rule/`, and T6.16 (the
rebase of open pull requests) in the Git adapters' templates.

The `upgrade` refresh of the issue forms is built with T6.08 and follows the pipeline: they are rendered under the same
gate, so an upgrade refreshes them and never reports them as removed. The `doctor` line that reports them is still to
come.

### What the adapters already give it

| Need | Built today | Where |
| --- | --- | --- |
| Create items, link them, move them between columns, close them | `create_item`, `link`, `move_item`, `close_item`, `columns`, `check_columns` of the 21 operations of `ProjectToolAdapter`, on seven registered adapters, the "no tool" one included | [`adapter/pm/`](../../extension/adapter/pm/README.md) |
| Claim a card | `assign`, `unassign` and `find_account` of the same interface, called from a thread, since the board tool is not the host | [`adapter/pm/tool.py`](../../extension/adapter/pm/tool.py) |
| Open a pull request once, label it, turn automerge on | `open_pull_request`, `ensure_label`, `label_pull_request`, `enable_automerge` of `GitHostAdapter` (awaited), which also guards the long-lived branches | [`adapter/git/`](../../extension/adapter/git/README.md) |
| Branch verdicts | `list_branches` (awaited), used by the survey | [`adapter/git/host.py`](../../extension/adapter/git/host.py) |
| Release and issue forms | `create_release` and `start_workflow` (reserved to a person), `issue_form_files`, `create_issue` (awaited) | [`adapter/git/host.py`](../../extension/adapter/git/host.py) |

## 💼 Business logic

| Rule | Why it matters | Source |
| --- | --- | --- |
| Long-lived branches change only through pull requests | `develop` and the main branch are never pushed to by hand or by an agent | [BR-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) |
| A branch is deleted only after a backup | A pruned branch can always be recovered with the command the prune prints | [BR-F6-04](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md) |
| Moving a card never changes a tracked file | The board can move at any time without dirtying a ticket's commit | [BR-F6-02](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md) |
| A release reaches the main branch by itself | No release commit or merge is made by hand | [BR-F6-03](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md) |
| A release is approved by the person named for it | The approval is asked before any suite or workflow, and is recorded in `approvals.json` | [BR-F9-02](../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md) |
| One board item per phase, epic and ticket | Creating the board twice makes no duplicate | [BR-F6-05](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md) |
| Columns map to each tool's own states | The same six ticket states fit GitHub Projects, Jira, GitLab and the rest | [BR-F6-06](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md) |
| A card move updates the tickets that waited on it | A ticket blocked by a finished one becomes ready at once | [BR-F6-07](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md) |
| Several people work on one project | Claims, approvals by named roles and everyone's work in progress | [D27](../../../../docs/specs/06-decisions/product/d27-several-people-work-with-the-tool.md) |
| A release builds every artefact it names, the same way every time | One version is written into each package, image and binary, each file gets a SHA-256 checksum in `sha256sums.txt`, and an archive has the same bytes on every system | [BR-F6-11](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md) |
| A customer issue becomes one board item | The issue is filed on the host first, then put in the first column, so that it is planned like any other item | [BR-F6-05](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md) |
| Agents never remove an approval | An issue an agent files waits for a person, who alone removes its approval label | [REQ-T08-04](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) |

### How a claim works

A claim says which person is working on a ticket, so that two people do not work on it at once (BR-F9-01). The rules
of a claim are these:

- **One person per ticket at a time.** A ticket held by someone else is refused with the conflict screen, which names
  the holder, the time since the claim, the state of the ticket and its pull request, and whether the caller may take it
  over ([S-F9-02](../../../../docs/specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md)).
- **Only a verified person claims.** The person is the active team member whose account the host credential names
  (`HOST_CREDENTIAL`), never the value of `git config`, which is not read. A person the machine states with `whoami --set`
  is recorded as `STATED`. A person who cannot be verified is refused, and so is an account of no active member ([D44](../../../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).
- **A done ticket cannot be claimed**, and a claim is written only when the tool confirms the assignee.
- **A hand-over is made by the holder only.** The receiver becomes the holder, and the claim records the person it came
  from (UC-F9-06).
- **Take-over is for a role that allows it.** A person may take a held ticket over only with the take-over right of
  their role. Otherwise the conflict screen is shown and nothing changes.
- **An idle claim is released after a set time.** A claim with no activity for 7 days is released by default
  (BR-F9-07). Activity is the newer of the claim's last activity and the last change of the ticket's `PROGRESS.md`. A
  ticket with a pull request, or in review, is never idle, and an idle time of 0 days means never.

### How the issue forms and the approval label work

The customer issue forms are the files the Git host reads to offer a bug report or a feature request
([UC-F6-07](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md)).
Their code is in [`issue/`](issue/), with one class per step:

- **The forms.** `IssueFormRender` ([`form.py`](issue/form/form.py)) renders the forms from the templates of the
  configured host, in `conf/templates/adapter/git/<host>/issue/`. The `config.yml` that selects the forms is a sibling
  template of those forms, so `_sources` adds it beside each listed form. A template that needs a value not set is
  skipped with its reason, and never raises. Nothing is written by the render: `render` returns one `RawFile` per form
  (its path, its text, its tool and its template, sorted by path), and `report` gives an `IssueFormReport` with the paths,
  the skipped forms and any degradation.
- **Degradation.** A host that cannot read a form says so, and the report carries the degradation. Bitbucket reads no
  issue form, so its forms are reported as a degradation that sends the issue to the project-management tool. On plain
  Git the feature is off: `IssueFormReport.off` is true, and nothing is rendered.
- **The filing.** `CustomerIssueFiling` ([`filing.py`](issue/filing/filing.py)) files one issue. It makes the labels on
  the host when they are missing, then creates the issue with its kind label (`bug` or `feature`) and, for an agent, the
  approval label. The issue is created on the host first. Then, when a board tool is set, it is moved to the first column
  of the board. A board failure is written to `board_problem` and never raised, because the issue already exists on the
  host. The body of the issue is never logged.
- **The approval.** `IssueApproval` ([`approval.py`](issue/approval/approval.py)) owns the approval label. `plannable`
  tells whether an item may be planned: it may not while it carries the approval label. `remove` takes the label off
  through the project-management tool, after `ApprovalLabelGuard`
  ([`label.py`](../../extension/adapter/git/label/label.py)) has refused the call when the caller is an agent
  (`SEGitHostReservedError`). Only a person removes it, on the host or here.
- **The errors.** `SEIssueFilingFailed` means the host refused or did not answer, and `SEIssueFilingUnavailable` means
  it cannot create issues. Both are in [`issue_errors.py`](issue/exception/issue_errors.py), under `SEIssueError`.

```mermaid
flowchart TD
    render[IssueFormRender: the forms of the host] --> templates[conf/templates: the forms and config.yml]
    render --> report[IssueFormReport: paths, skipped, degradation]
    file[CustomerIssueFiling.file] --> labels[ensure the labels on the host]
    file --> create[GitHostAdapter.create_issue: kind label, approval label for an agent]
    create --> board[ProjectToolAdapter: first column]
    board -->|fails| problem[board_problem, never raised]
    approve[IssueApproval.remove] --> guard{caller is an agent?}
    guard -->|yes| refuse[SEGitHostReservedError]
    guard -->|no| tool[ProjectToolAdapter.remove_label]
    plan[IssueApproval.plannable] --> label{approval label set?}
    label -->|yes| no[not plannable]
```

### The verdict of a branch

Each branch gets one verdict, which says whether `prune` may delete it or `rebase` may move it. The checks run in this
order, and the first one that decides stops the judgement:

1. **Protected.** The main and the development branch are always kept (`protected`).
2. **In use.** A branch checked out in the main checkout, in the worktree of the project root or in a locked worktree is kept (`open`).
3. **Open ticket.** A branch whose ticket (read from its name, as `T6.05`) is not done is kept (`open`). This check
   comes before the ancestor check, because a new branch of an open ticket has no commit yet.
4. **References.** Each reference of the branch (the local one, then the remote one) is judged against the base:
   - not comparable with the base: live, `not-comparable`, never rebased blindly;
   - an ancestor of the base: merged, `ancestor`;
   - no commit of its own that is missing from the base (`git cherry` marks none with `+`, and it has no merge
     commit of its own): merged, `integrated`;
   - every own commit belongs to done tickets: abandoned, `superseded`;
   - otherwise: live, `own-commits`.

With several references, the verdict that keeps the most wins, so a reference that cannot be compared is never lost
to a merged one on the other side.

**The base** is the development branch when it exists, otherwise the main branch, read on the remote when the fetch
succeeded, else locally. When the base is the main branch, the report says that the verdicts are given against it.

**Without a remote**, nothing is fetched and the host is never asked: the branches are judged locally only. **When the
fetch fails** or the host does not list its branches, the report says so and the remote is treated as absent. **In a
shallow clone**, a branch that cannot be compared is left live, and the report says so, because history may be missing.
A branch whose name holds a forbidden character is skipped, with a note.

- **Only the comments of the team's people are acted on (BR-F6-08).** A comment is acted on only when its author is an
  active person of `team.people` or a listed bot. Any other author is `not-allowed`: the comment is reported, never fixed.
- **A fix round starts only for a ticket of the person.** A draft pull request, one with no ticket and one whose ticket
  is not claimed by the person are shown with their status and their comments counted, but never fixed (UC-F6-08, A5
  and A6).
- **Few and simple comments only.** The allowed comments of a pull request are counted against `board.watch.max-comments`.
  Each is judged by a read-only agent, and a `simple` answer must also pass the deterministic bounds: it names exactly one
  file of the diff, that file is not protected, and the comment asks for no reserved action. A round opens only when
  every pending comment is simple. **An allowed comment judged not simple, a reported one included, holds every round of
  its pull request until that comment is edited.**
- **A round waits for the person.** A fix round stops at its first gate, `plan-approval`, and no second round starts
  while one waits for the person.
- **The watch never changes the host.** No reserved operation is called and no tracked file changes. The watch files
  live in `.git/hscaffold/watch/`, untracked, and the body of a comment is never kept.

## ⚙️ How it works

The branch verdicts are read-only. Only `prune` writes, and it does so in a fixed order.

```mermaid
flowchart TD
    create[hscaffold board create or refresh] --> creation[BoardCreation: the roadmap on the tool]
    creation --> outline[BoardOutline: phases, epics, tickets]
    creation --> update[refresh: update changed items, keep labels and assignees, never close or delete]
    creation --> file[BoardFile: .hscaffold/board.json]
    creation --> tool[ProjectToolAdapter: create, link, board address]
    cmd[hscaffold board branches / prune] --> flow[BoardFlow: harness.yaml]
    flow --> prune[BranchPrune]
    prune --> survey[BranchSurvey: base, branches, verdicts]
    survey --> repo[BranchRepository: Git reads]
    survey --> judge[BranchJudge: verdict per branch]
    judge --> tick[BranchTicket: ticket ids]
    survey --> host[GitHostAdapter: list branches]
    prune --> bak[BranchBackup: bundle, verified]
    prune --> del[delete: host copy, worktree, local, tracking]
    prune --> reb[BranchRebase: live branches]
    prune --> fwd[BranchForward: checked-out work branch, fast-forward only]
```

1. **Survey.** `BranchSurvey` checks that the folder is in a repository, fetches the remote's branches into their
   tracking references (`+refs/heads/*:refs/remotes/<remote>/*`), asks the host for its list when it has one, and
   chooses the base.
2. **Judge.** `BranchJudge` gives each name a verdict, in the order of [the verdict of a branch](#the-verdict-of-a-branch).
   Each verdict is a `BranchVerdict`, whose action follows its kind: `delete` for merged and abandoned, `rebase` for
   live, `none` for kept. The verdicts go into a `BranchReport`, sorted by name.
3. **Print.** `branches` prints the verdicts. `prune --dry-run` prints what would be deleted and rebased, and stops there.
4. **Backup.** `BranchBackup` writes one bundle, `hscaffold/backups/branches-<stamp>.bundle`, under the common Git
   folder, before any deletion. It holds each doomed branch and its tracking reference. The uncommitted work of a
   worktree that is removed is committed on an index of its own, under `refs/hscaffold-backup/`, and the bundle is
   verified. A failure removes the partial bundle and raises `SEBranchBackupFailed`: nothing is deleted.
5. **Delete.** Each doomed branch goes in this order: the host copy, the worktree, the local branch, the tracking
   reference. The first failure keeps what is left of that branch, and the next branch goes on.
6. **Restore.** The prune prints the bundle and the command that brings the branches back, for example
   `git fetch "<bundle>" "refs/*:refs/*"`.
7. **Rebase.** With `--rebase-live`, `BranchRebase` rebases each live branch onto the base, one after the other. A
   branch with a worktree is rebased there, another in a temporary worktree beside the checkout, so the main checkout
   is never touched. A dirty worktree or a conflict is left as it was.
8. **Fast-forward.** Still with `--rebase-live`, `BranchForward` ([`branch/forward/`](branch/forward/forward.py)) moves the
   branch checked out in the repository's folder forward to the development branch, but only when it holds no commit of
   its own and Git can do it as a fast-forward (`merge --ff-only`, with automatic stashing turned off). A branch that
   holds commits of its own, or that Git cannot fast-forward without touching uncommitted work, is left as it is and
   reported as skipped. Uncommitted work is never discarded, the main and development branches are never moved, and
   nothing is reset, rebased, force-pushed or pushed. A Git failure is reported and makes the command fail. The rule is
   [BR-F5-16](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md)
   and [REQ-T13-01](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)
   (D63), as the class's docstring names them.

### How a card moves

The board moves the card of a ticket as the ticket progresses, through the `board/column/` and `board/move/` folders
([UC-F6-02](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md),
[FL-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md)).
The steps of a move are these:

1. **The state.** Each step of a ticket command is named as a state: `BoardMove.state_of` turns a `TicketStep` into a
   `TicketState` (backlog, ready, planned, running, in-review or done). `BoardColumn` ([`column.py`](column/column.py))
   then gives the column of that state from `project-management.columns` in `harness.yaml`, with the six defaults for
   the states that are not written. The mapping is kept to the tool's own columns ([BR-F6-06](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md),
   [REQ-T04-05](../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)).
   A tool that lacks the column is reported, and no move is made.
2. **The item.** The item of the ticket is read from the tracked board file, which is only read. The adapter's
   `move_item` moves the item to the column, and `BoardCacheFile` ([`cache.py`](move/cache/cache.py)) records the column
   in the untracked cache, `<git-dir>/hscaffold/board-items.json`. No tracked file changes
   ([BR-F6-02](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)).
3. **The epic and the phase.** `ParentMove` ([`parent.py`](move/parent/parent.py)) moves the epic, then the phase, of the
   ticket to the column their children give. `ParentColumn` ([`parent.py`](column/parent/parent.py)) works the state out
   from the children: done when every child is done, running when a child is planned, running or in review, or when one
   is done, ready when a child is ready, else backlog. **A parent whose children only wait never shows as running.**
4. **Waiting tickets.** On Done, `WaitingMove` ([`waiting.py`](move/waiting/waiting.py)) moves to Ready each ticket whose
   `blocked_by` are now all Done, and only from Backlog. A card that a person moved by hand is left as it is until a full
   sync. The writes are spaced by `WritePace` ([`pace.py`](move/pace/pace.py)), which has no limit unless one is given, so
   the adapter's own wait-and-retry applies: its HTTP client sends through `HttpExchange`, with the retries of `AdapterCallGuard`. The move calls the adapter directly. A refused write or a tool that is down keeps the remaining moves pending,
   reported in one line, and the next move replays them ([BR-F6-07](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md),
   [UC-F6-02](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)).
5. **Done.** `BoardClosing` ([`closing.py`](move/closing/closing.py)) closes the item of a done ticket first, then the
   epic, the phase and the milestone left with nothing open.
6. **A tool that is down.** The move stays pending in the cache, and the next move replays it, in order, through
   `PendingReplay` ([`replay.py`](move/replay/replay.py)). A failure is reported on the console and never stops a run.
7. **No tool.** When no project tool is set, or the item is missing, no move is made and the outcome says so.

`BoardMove.step(ticket_id, TicketStep)` is the one call each ticket command makes. The plan, run and finish commands
of the ticket module are not wired to it yet: that comes after T5.24 releases
[`module/ticket/README.md`](../ticket/README.md).

```mermaid
flowchart TD
    step[BoardMove.step: ticket id and TicketStep] --> state[state_of: TicketState]
    state --> column[BoardColumn.mapping: column of the state]
    column -->|no tool| none[NO_TOOL: no move]
    column -->|column missing| missing[COLUMN_MISSING: no move]
    column --> send[await ProjectToolAdapter.move_item: coroutine, no thread]
    send -->|tool down| pending[PENDING: kept in the cache]
    send -->|moved| cache[BoardCacheFile: column recorded, untracked]
    cache --> parents[ParentMove.follow: epic, then phase]
    parents --> done{state is done?}
    done -->|yes| closing[BoardClosing.close: item, epic, phase, milestone]
    pending --> replay[PendingReplay: next move replays it]
    closing --> waiting[WaitingMove: Backlog tickets whose prerequisites are Done move to Ready]
    waiting --> pace[WritePace: spaced writes, no limit unless given]
    waiting -->|refused or tool down| pending
```

### How the sync works

`hscaffold board sync [--dry-run]` gives the whole board the state of the repository. `BoardSync` ([`sync.py`](sync/sync.py))
reads `harness.yaml` and recomputes every column with `TicketStates` ([`state.py`](sync/state/state.py)) from the
repository: Done when merged on the development branch, In review once committed, a cached Running or In review kept,
Running once the run journal exists, Planned once the plan is written, Ready when every prerequisite is merged, Backlog
otherwise, and epics and phases from their children. It reads the tool once, moves each card that differs with
`CardAlignment` ([`card.py`](sync/card/card.py)), paced by `WritePace`, closes what is done with `BoardClosing`, and
rebuilds the cache, which is written only when it changed. `--dry-run` prints the moves and the closes, and writes
nothing. With no tool there is no move and no error. A tool that cannot be read raises `SEBoardSyncToolFailed`
([`board_sync_errors.py`](sync/exception/board_sync_errors.py)). A merged ticket whose prerequisite is not Done stays
Done and is reported. The command is `SyncCommand` of [`command/board/sync/sync.py`](../../command/board/sync/sync.py).
The rules are [UC-F6-02](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md) (A1, A2),
[FL-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md),
[BR-F6-02](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md) and
[NFR-REL-09](../../../../docs/specs/05-non-functional/reliability-and-repeatability.md).

```mermaid
flowchart TD
    read[BoardSync.sync: read harness.yaml] --> tool[Read the tool once: no tool means no move]
    tool -->|cannot be read| failed[SEBoardSyncToolFailed]
    tool --> states[TicketStates.recompute: every column from the repository]
    states --> align[CardAlignment.align: each card that differs, paced by WritePace]
    align --> closing[BoardClosing.close: each closable item]
    closing --> dry{dry-run?}
    dry -->|yes| print[Print the moves and the closes, write nothing]
    dry -->|no| write[Rebuild the cache, written only when changed]
```

### How a claim is taken

`TicketClaim` takes, hands over and releases the claims of tickets. Each operation reads the board item of the ticket
through the project-management adapter, writes the assignee only through that adapter, and then records the claim in the
untracked file `<git-dir>/hscaffold/claims.json`, which the Git folder holds and Git never tracks.

```mermaid
flowchart TD
    take[TicketClaim.take: a ticket id] --> verify[Claimant: the verified person and how]
    verify --> item[ClaimItem: read the board item]
    item --> open{done or closed?}
    open -->|yes| refuse[SEClaimTicketDone]
    open -->|no| held{held by someone?}
    held -->|no| assign[ClaimItem: assign, then read it back]
    held -->|yourself| keep[nothing changes]
    held -->|another, idle| assign
    held -->|another, take-over allowed| assign
    held -->|another, no right| screen[ClaimConflictScreen: who holds it]
    assign --> record[ClaimFile: write the claim to claims.json]
    record --> done[print the claim and the next step]
```

1. **Verify.** `Claimant` finds the person from the account the git host gives, which must belong to an active person of
   `harness.yaml`, and records how: `host-credential`, or `stated` when the person was stated on this machine.
2. **Read.** `ClaimItem` reads the board item of each ticket through `ProjectToolAdapter`. A done or closed item raises
   `SEClaimTicketDone` at once.
3. **Assign.** `ClaimItem.assign` asks the tool for the assignee, then **reads the item back** and checks that the
   assignee is the account it asked for. A failed read-back raises, so the claim file is never written for a claim the
   tool did not keep.
4. **Record.** `ClaimFile` writes `claims.json` in the Git folder: `<git-dir>/hscaffold/claims.json`, the folder of the
   `gitdir:` line when the checkout is a worktree. It writes the register as a `ClaimRegister` and reads nothing back:
   only `ClaimItem.assign` reads the tool back.
5. **Conflict.** `ClaimConflictScreen` prints the holder, the state and the pull request of the ticket, and says whether
   the caller may take it over. The take then reports a failure for that ticket and changes nothing.
6. **Hand over and release.** `hand_over` checks that the caller holds the ticket, then moves the assignee to the
   receiver and records the previous holder. `release` removes the assignee and the record, and only the holder or a
   person with take-over may do it. `release_idle` releases every idle claim, one after the other.

The verdict of the idle rule is `IdleClaim`: the newer of the record's last activity and the modification time of
`PROGRESS.md`, compared with the idle days, 7 by default, in UTC.

### How a branch is published

`hscaffold board publish` pushes the branch checked out in the project and opens its pull request, with the automerge
label and setting, to the branch of its GitFlow base. The flow is `BranchPublication`
([`publication.py`](publication/publication.py)), which uses `PublicationBranch`
([`branch/`](publication/branch/branch.py)) for the GitFlow rule, and `GitHostAdapter` for the host. The refusals come
before anything is pushed. It never merges: the host's automerge does, once CI passes (BR-F6-01, REQ-T08-04).

```mermaid
flowchart TD
    cmd[hscaffold board publish --title --body-file] --> body[read the body file as UTF-8]
    body --> current[PublicationBranch.current: the checked-out branch]
    current --> check{long-lived, feature/tickets, or outside the prefixes?}
    check -->|yes| refuse[SEPublicationBranchRefused: nothing is pushed]
    check -->|no| base[base: main for release/ and hotfix/, development otherwise]
    base --> push[GitHostAdapter.push_branch]
    push -->|host refuses the branch| refuse2[SEPublicationBranchRefused]
    push -->|host cannot push| nopush[warning: nothing is pushed, and what to do instead]
    push -->|push fails| fail[SEPublicationPushFailed]
    push --> plain{host has pull requests?}
    plain -->|no| manual[print: git switch base, git merge --no-ff branch]
    plain -->|yes| find[find the open pull request of the branch]
    find -->|found| label[label it automerge]
    find -->|none| open[open one to the base, with title and body]
    open -->|refused or no answer| prefail[SEPublicationPullRequestRefused]
    open -->|degraded| warn[warning: no pull request]
    open -->|opened| label
    label --> am[enable automerge, where the host has it]
    am -->|refused| amfail[SEPublicationAutomergeRefused]
    am --> done[print the address of the pull request]
```

1. **Read the body.** `--body-file` is read as UTF-8 text, and an empty body is used without it. An unreadable file
   raises `SEPublicationBodyUnreadable` (exit code 2) before anything else.
2. **Find the branch.** `PublicationBranch.current` reads the branch checked out in the project. A detached HEAD or a
   folder that is no repository raises `SEPublicationBranchRefused` (exit code 2).
3. **Refuse what must not be published.** `PublicationBranch.check` refuses, with exit code 2 and nothing pushed:
   - the main and the development branch, which change only through pull requests;
   - the shared `feature/tickets` branch;
   - a name that starts with none of `feature/`, `bugfix/`, `release/` or `hotfix/`, or a bare prefix.
4. **Choose the base.** `PublicationBranch.base` gives the main branch for `release/` and `hotfix/`, and the
   development branch for the other prefixes.
5. **Push.** The host pushes the branch. A host that reserves the branch raises `SEPublicationBranchRefused`; a refused,
   unreachable or missing host raises `SEPublicationPushFailed` (exit code 1). A host that cannot push returns a
   degradation: a warning says that nothing is pushed and what a person does instead, and the command ends with success.
6. **Plain Git.** On a host without pull requests (plain Git, REQ-T03-05), the command prints the branch and its base,
   then the two commands a person types to merge it: `git switch <base>` and `git merge --no-ff <branch>`. It ends with
   success, and no pull request is made.
7. **Find or open the pull request.** `find_pull_request` looks for an open pull request of the branch. When there is
   none, `open_pull_request` opens one to the base, with the title (the branch name without `--title`) and the body. A
   refusal or a silent host raises `SEPublicationPullRequestRefused` (exit code 1), with the branch still pushed. A
   degradation is a warning, and the command ends with success. An existing pull request is reused, so a second run
   opens none.
8. **Label.** The label is `automerge`, or `git.automerge-label` of `harness.yaml` when it is set. On a host with
   labels, a missing label is created with the colour `0e8a16`, and the pull request gets it when it lacks it. A refusal
   to label raises `SEPublicationAutomergeRefused` (exit code 1).
9. **Automerge.** On a host with automerge, the setting is turned on for the pull request, and a refusal raises
   `SEPublicationAutomergeRefused` (exit code 1). A host with neither labels nor automerge gets a warning that the pull
   request waits for a person.
10. **Done.** The command prints the address of the pull request and ends with success. A host that refuses the
    credential after the push raises `SEPublicationCredentialMissing` (exit code 1), which asks for
    `hscaffold credentials set <host>`. A credential refused during the push itself surfaces as the host's own error.

**Warnings of a degraded host.** Each step the host cannot do is printed as a warning and never raised, so that the
command still ends with what it did. The warning names the reason and what a person does instead.

**Nothing merges.** The flow never merges, deletes, protects, starts a workflow or releases. The merge is the automerge
of the host, once the checks pass.

### The options of `prune`

| Option | Effect |
| --- | --- |
| `--dry-run` | Prints what would be deleted (and rebased with `--rebase-live`). Writes no bundle and deletes nothing |
| `--rebase-live` | Rebases the live branches onto the base afterwards, then fast-forwards the checked-out work branch to the development branch when it holds no commit of its own. Nothing is pushed |
| `--force` | Changes no verdict. It prints that the main and the development branches are never rebased, reset, force-pushed or deleted, and the command then fails |

**Nothing is pushed**: a rebase or a fast-forward moves local branches only, and a deletion of a host copy is the only remote change.
The main and development branches are never rebased, reset or force-pushed.

### Limits

- **A squashed branch is live**: its commits are not in the base under their own ids, and its subjects do not all
  belong to done tickets, so it is never deleted as merged.
- **Ignored files are not saved** in the backup bundle, as they are not in Git.
- **Nothing is pushed** by a rebase: a rebased branch that is on the host keeps its old copy there until someone pushes it.

The classes, as they are:

```mermaid
classDiagram
    direction LR
    class BoardFlow {
        +root: Path
        +harness() HarnessConfig
    }
    class BranchPrune {
        +dry_run: bool
        +rebase_live: bool
        +force: bool
        +prune() ExitCode
    }
    class BranchSurvey {
        +survey() BranchReport
        +adapter() GitHostAdapter
    }
    class BranchJudge {
        +judge(name, references, location, done, in_use) BranchVerdict
    }
    class BranchTicket {
        +of_branch(name) str
        +of_subject(subject) str
        +done(subjects) Set~str~
    }
    class BranchRepository {
        +check()
        +fetch(remote) bool
        +heads() List~BranchReference~
        +tracked(remote) List~BranchReference~
        +ancestor(reference, base) bool
        +delete_local(name)
        +delete_tracked(remote, name)
    }
    class BranchBackup {
        +write(doomed, remote) Path
        +restore_command(bundle) str
    }
    class BranchRebase {
        +rebase(verdicts, base, base_reference) bool
    }
    class BranchReport {
        +base: str
        +base_reference: str
        +remote: Optional~str~
        +verdicts: List~BranchVerdict~
        +doomed() List
        +live() List
    }
    class BranchVerdict {
        +branch: str
        +verdict: BranchVerdictKind
        +reason: BranchReason
        +action: BranchAction
    }
    class BoardCreation {
        +dry_run: bool
        +created: int
        +existing: int
        +linked: int
        +create() ExitCode
    }
    class BoardOutline {
        +records() List~BoardRecord~
    }
    class BoardFile {
        +path() Path
        +read() BoardRegister
        +write(register)
    }
    BoardFlow <|-- BoardCreation
    BoardCreation --> BoardOutline
    BoardCreation --> BoardFile
    BoardFlow <|-- BranchPrune
    BranchPrune --> BranchSurvey
    BranchPrune --> BranchBackup
    BranchPrune --> BranchRebase
    BranchSurvey --> BranchJudge
    BranchSurvey --> BranchRepository
    BranchJudge --> BranchTicket
    BranchSurvey --> BranchReport
    BranchReport --> BranchVerdict
    class BranchPublication {
        +title: Optional~str~
        +body_file: Optional~Path~
        +publish() int
    }
    class PublicationBranch {
        +check(branch)
        +base(branch) str
        +current() str
    }
    BoardFlow <|-- BranchPublication
    BranchPublication --> PublicationBranch
    class IssueFormRender {
        +render(config) List~RawFile~
        +report(config) IssueFormReport
    }
    class CustomerIssueFiling {
        +file(title, body, kind) FiledCustomerIssue
    }
    class IssueApproval {
        +plannable(item) bool
        +remove(tool_id) Optional~Degradation~
    }
    CustomerIssueFiling --> IssueLabels
    IssueApproval --> ApprovalLabelGuard
    BoardFlow <|-- BoardMove
    BoardMove --> BoardColumn
    BoardMove --> BoardCacheFile
    BoardMove --> PendingReplay
    BoardMove --> ParentMove
    BoardMove --> BoardClosing
    BoardMove --> WaitingMove
    WaitingMove --> WritePace
    BoardFlow <|-- BoardSync
    BoardSync --> TicketStates
    BoardSync --> CardAlignment
    BoardSync --> BoardClosing
    CardAlignment --> WritePace
    class WaitingMove {
        +waiting(register, roadmap_id) List~BoardRecord~
        +ready(cache, record) bool
        +unblock(cache, register, record) BoardCache
    }
    class WritePace {
        +wait() float
    }
    class BoardSync {
        +sync() ExitCode
    }
    class TicketStates {
        +recompute(register, cache) BoardCache
        +committed() Set~str~
        +planned(ticket_id) bool
    }
    class CardAlignment {
        +align(cache, register, items, target, missing) BoardCache
        +closable(cache, register, target) List~BoardRecord~
    }
    ParentMove --> ParentColumn
    class BoardColumn {
        +mapping(config) ColumnMapping
        +missing(adapter, mapping, state) Optional~str~
    }
    class ParentColumn {
        +state(children) TicketState
    }
    class BoardCacheFile {
        +path() Path
        +read() BoardCache
        +write(cache)
    }
    class PendingReplay {
        +replay(cache, register, skip) BoardCache
    }
    class ParentMove {
        +follow(cache, register, record) BoardCache
    }
    class BoardClosing {
        +close(cache, register, record) BoardCache
    }
    class BoardMove {
        +state_of(step) TicketState
        +step(ticket_id, step) BoardMoveOutcome
        +move(ticket_id, state) BoardMoveOutcome
    }
```

### How `board create` works

`hscaffold board create` puts the roadmap on the project-management tool. It is one class, `BoardCreation`, in
[`board/creation/`](board/creation/creation.py), which the command calls once. It runs in this order:

1. **Configuration.** `BoardFlow` reads `harness.yaml`. With no tool set (`none`), it prints that the roadmap stays in
   files only, and it exits with success (REQ-T04-06).
2. **Access.** `AdapterLookup` builds the tool's adapter from the configuration, and `check_access` asks it whether the
   credential works. A refused credential raises `SEBoardCreationToolRefused`, which names the command that sets it.
3. **Outline.** `BoardOutline` reads the phase pages and the ticket graph of the roadmap, and gives the records in
   order: the phases by number, the epics by number, then the tickets by phase and number. A phase page missing, or a
   malformed roadmap, raises before anything is created.
4. **Register.** `BoardFile` reads `.hscaffold/board.json`, the tracked record of what is already on the board. Each
   record whose roadmap id is not in it is missing, and the others are counted as already there.
5. **Dry run.** With `--dry-run`, `BoardCreation` prints how many phases, epics and tickets would be created, and stops
   there. It writes nothing and creates nothing.
6. **Create.** The tool creates the project, then each missing record in order. Each item is created with its title,
   its body (the kind, the roadmap id, the parent and the prerequisites), and a milestone when the tool has them. Then
   its links are made: an epic or a ticket is linked to its parent, and a ticket to each ticket that blocks it.
7. **Record at once.** As soon as an item is created, the register gets its tool id and its address, and
   `.hscaffold/board.json` is written. A failed run therefore resumes where it stopped, and an item already recorded is
   never created again. A failure of the tool raises `SEBoardCreationToolFailed` and says to run the command again.
8. **Address.** When the tool gives a board address, it is written to the file and printed.

### How `board refresh` works

`hscaffold board refresh [--dry-run]` runs the same `BoardCreation` after the roadmap has changed
([UC-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md),
[BR-F6-05](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md)).
It creates the new items and their links, as `create` does, and then:

- **Updates** each registered item whose page changed its title, its parent or its prerequisites. Its labels and its
  assignee are left as they are, and the register keeps its place in the roadmap order.
- **Never closes or deletes** an item whose page left the roadmap: it stays on the board as it is.
- **Writes nothing with `--dry-run`**: it prints how many items would be created and updated, and stops there.

The register is changed in place by `BoardRegister.replaced`, and each update is written at once, as the creation is.

The command prints a line with the counts of created items, existing items and links made. A tool that cannot do a
step (a degraded operation) is reported as a warning, with what is done instead, and the run goes on.

**No tool.** With the tool `none`, the command only prints that the roadmap stays in files, and no file is written.

**What this ticket does not do.** The mapping of the six ticket states to columns, the first column of a new item and
the local cache of the board belong to T6.02. Until then, `board create` does not move a card, and the columns are
those the adapter gives.

### The release flow

`hscaffold release [<version>]` cuts a version. The flow is in [`release/`](release/), and it runs in one of two places:
on the host's release workflow, which the person starts, or on this machine with the hidden `--local` option, which the
host's release job runs. A release never commits, merges, tags, pushes or creates a branch from the flow itself
([BR-F6-03](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md)).

```mermaid
flowchart TD
    cmd[hscaffold release version] --> guard{started by an agent?}
    guard -->|yes| refuse[SEReleaseReserved]
    guard -->|no| plan[ReleaseVersions and ReleaseHistory: last tag, version, changes]
    plan --> dry{--dry-run?}
    dry -->|yes| stop[print the plan, change nothing]
    dry -->|no| where{--local, or no workflows on the host?}
    where -->|yes| job{the release job of the host?}
    job -->|yes| local
    job -->|no| approve[ApprovalGuard: the person named in team.approvers.release]
    approve -->|refused| nothing[nothing started]
    approve --> local[ReleaseSuites: run the CI steps of the packs]
    local --> reports[ReleaseReports: one JUnit report per suite, one verdict]
    reports --> docs[ReleaseDocuments: changelog, notes, test report, raw reports]
    docs --> print[print the Git commands that finish by hand]
    where -->|no| host[check the credential, the pushed branch, then the person's yes]
    host --> approveh[ApprovalGuard: the approval, after the confirmation]
    approveh -->|refused| nothing
    approveh --> start[GitHostAdapter.start_workflow: the release.yml of the host]
    start --> follow[follow the run every 10 s, for at most one hour]
    follow --> hostjob[host job: hscaffold release --local, then a pull request to main]
    hostjob --> merged[automerge merges, the tag and the release are published, main is merged back]
```

1. **Plan.** `ReleaseFlow.release()` refuses a process started for an agent (the variable `HSCAFFOLD_AGENT` is set), then
   reads the tags of the repository. `ReleaseVersions` finds the last `v<x.y.z>` tag and chooses the version: the next
   minor one when none is given. A version at or below an existing tag is refused, so a repeated release of the same
   version does nothing twice. `ReleaseHistory` lists the changes since the last tag, one `ReleaseChange` per pull request
   or branch, with its kind (`feature`, `bugfix`, `hotfix`, `release` or `other`).
2. **Test.** `ReleaseSuitesFactory` builds one `ReleaseSuites` run, an `AsyncRunnable`, which runs the CI steps of the
   language packs in a temporary folder and writes one JUnit report per suite. Nothing is written under the project root
   during this step, and no step output is logged.
3. **Judge.** `ReleaseReports` reads the reports into `SuiteResult` records, and `verdict` gives `PASSED` only when every
   suite passed.
4. **Write.** `ReleaseRecord` gathers the version, the tag `v<version>`, the branch `release/<version>`, the head commit
   of the development branch and the verdict. `ReleaseDocuments` checks and renders every text before the first byte is
   written: the changelog section in `CHANGELOG.md`, `docs/releases/v<version>/RELEASE_NOTES.md`,
   `docs/releases/v<version>/TEST_REPORT.md` and the raw reports under `docs/releases/v<version>/tests/`. A failed suite
   writes nothing and raises `SEReleaseSuiteFailed`. `ReleaseFlow` writes these documents on the event loop, with no
   thread.
5. **Hand over.** Locally, the flow prints the Git commands that the person runs to finish: create `release/<version>`,
   commit the documents, merge into the main branch with `--no-ff`, tag, merge back and delete the release branch.
6. **On the host.** `_on_host` checks that the person's credential works, that the development branch is on the remote,
   and that the person answered yes to the question (a missing answer, or no terminal, is read as no). It then
   starts the workflow of the host's pipeline with the `version` input, and follows the run. A failed run raises
   `SEReleaseSuiteFailed`; a time-out prints the address of the run, which goes on without the flow.

**The approval.** A release asks for one approval, from a person. `ReleaseFlow` asks the person named in
`team.approvers.release` to approve it ([UC-F9-05](../../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md),
alternative 1c). With `--local` on a person's machine, or on a host without workflows, the approval comes before any
suite runs; on the host, it comes after the person's yes to the question and before the workflow starts. Only a person
named for the approval may give it ([BR-F9-02](../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)).
The approval is recorded in `docs/releases/v<version>/approvals.json`, and the flow prints `release approved by <person>
(<role>)`. A refused approval starts nothing: no suite runs, no document is written and no workflow is started.

The host's release job asks and records nothing: it is a `--local` run in which the variable of the host's CI
(`GITHUB_ACTIONS`, `GITLAB_CI` or `BITBUCKET_BUILD_NUMBER`) is set, and its identity is a token or a release user, never
the person who approved. So the record of a release on the host is written in the person's working tree only. The job
does not receive it, and the flow never commits (BR-F6-03): it prints the path, and the person commits that file to keep
the approval with the release. A workflow started by hand on the host asks no approval here, so who may start it is
for the rights of the host to decide.

**The host's release job** is rendered from `templates/adapter/git/<host>/pipeline/release.yml` by
[`PipelineRender`](../setup/generation/pipeline/render.py), after the jobs it waits for. The job runs
`hscaffold release "$VERSION" --local`, opens a pull request from `release/<version>` to the main branch with the
`automerge` label, waits for it to merge, tags the main branch, publishes the release and merges the main branch back
into the development branch.

**A host without workflows** (a plain Git host) takes the local path, so the release is always written the same way.

> [!NOTE]
> `ReleaseFlow` is a plain class that asks the other classes for each step. The suites run in `ReleaseSuites`, an
> `AsyncRunnable` built by `ReleaseSuitesFactory`, and the writes are in `ReleaseDocuments`. The classes are in [`release/`](release/).

### How a release's artefacts are built

A release builds the artefacts its `harness.yaml` names under `release.artefacts` ([REQ-T02-07](../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)).
The steps are in [`release/artefact/`](release/artefact/), and they only render, write and check files: nothing in this
folder publishes an artefact: the host's release job gathers, attaches and publishes them, as
[the next section](#how-a-release-publishes-its-artefacts) shows. The version of the
release is the one the flow chose, `x.y.z` ([BR-F6-11](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)).

```mermaid
flowchart TD
    config[harness.yaml: release.artefacts] --> version[ArtefactSteps: the version step of each pack]
    version --> builds[ArtefactSteps: one build step per artefact]
    builds --> package[package: the build of its pack]
    builds --> image[image: docker buildx build --tag image:version]
    builds --> binary[binary: its command]
    builds --> archive[ArtefactArchive: .tar.gz and .zip]
    binary --> outputs[ArtefactOutputs: versioned copies]
    package --> check[ArtefactVersionCheck: every package file gives the version]
    check --> checksums[ArtefactChecksums: sha256sums.txt]
    outputs --> checksums
    archive --> checksums
    image --> checksums
```

1. **Version.** `ArtefactSteps.version_steps` renders, pack by pack, the `release` command of each pack that builds a
   package, for the folders of that pack's packages, in the order of `release.artefacts`. A harness without a `release`
   section renders no step. A version that is not `x.y.z` is refused with `SEReleaseVersionRefused`, before any step
   is rendered.
2. **Build.** `ArtefactSteps.build_steps` renders one step per artefact, in the order of `release.artefacts`, but for an
   archive, which the engine makes itself:
   - a **package** runs the build of its pack, in its folder; a pack that is not given, or that returns no artefact of
     the name, raises `SEArtefactPackMissingError`;
   - an **image** runs `docker buildx build --file <dockerfile> --tag <image>:<version> <context>`, with `Dockerfile`
     and `.` by default;
   - a **binary** runs its `command` in its folder, as the arguments of one step, with no shell.
3. **Outputs.** `ArtefactOutputs.collect` copies each output of a binary into the artefacts folder under its versioned
   name. `ArtefactOutputs.versioned_name` puts the version before the first suffix, so `tool.bin` becomes
   `tool-1.2.3.bin`, and a name that already holds the version is kept. An output that is not a file raises
   `SEArtefactFileMissingError`.
4. **Archive.** `ArtefactArchive.make` writes a `.tar.gz` and a `.zip` of the files that the `paths` of the artefact
   match. The bytes depend only on the names and the contents of the files, never on the system, the file times, the
   modes or the order of the listing: every member has the same date (1 January 1980), the same mode (`0644`) and the
   same Unix system in its zip entries, and both archives are compressed at level 9. A link that leads outside the
   project is refused, so that no file of the machine is published.
5. **Version check.** `ArtefactVersionCheck.check` reads the version from the metadata of each package file, in memory:
   the `METADATA` of a wheel, the `PKG-INFO` of a source distribution and the `package/package.json` of an npm package.
   A file of another version raises `SEArtefactVersionMismatchError`, and metadata that cannot be read raises
   `SEArtefactMetadataUnreadableError`.
6. **Checksums.** `ArtefactChecksums.find` lists the files that match the patterns of an artefact under its folder, and
   raises `SEArtefactFileMissingError` when none does. `ArtefactChecksums.record` gives each file an `ArtefactFile`
   ([`model/module/board/release/artefact/file/`](../../model/module/board/release/artefact/file/file.py)) with its
   relative path and its SHA-256 digest, read in chunks of 1 MiB. `ArtefactChecksums.write` writes `sha256sums.txt`, one
   line `<sha256>  <path>` per file, sorted by path, with line feed endings on every system.

The errors all extend `SEArtefactError`, whose exit code is a failure: `SEArtefactFileMissingError`,
`SEArtefactMetadataUnreadableError`, `SEArtefactPackMissingError` and `SEArtefactVersionMismatchError`, each in
[`release/artefact/exception/artefact_errors.py`](release/artefact/exception/artefact_errors.py).

### How a release publishes its artefacts

Once the tag of a release exists, the host's release job hands its built files on. It gathers them, attaches them to the
host's release or publishes one artefact, and it does so only on the host: a release made on a person's machine builds its
files and prints the publications the person runs ([UC-F6-11](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md),
[FL-F6-03](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md),
[BR-F6-11](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)).
The job is [`ReleaseHostJob`](release/job/job.py), and the publication decisions are in [`publish/`](release/publish/).

```mermaid
flowchart TD
    tag[Tag of the release exists] --> artefact{Artefact named by the job}
    artefact -->|none| gather[gather: copy the built files into release.artefacts-dir]
    artefact -->|one, part of the release| gather
    gather --> attach[attach: create the host release with the note and the files]
    gather --> check[ArtefactIndex: SHA-256 of the file already published, folder addresses only]
    check --> decide[ArtefactPublication.decide]
    decide -->|same checksum| skip[SKIP: already published, nothing sent]
    decide -->|other checksum| refuse[REFUSE: SEReleasePublicationRefused, nothing sent]
    decide -->|no file yet| secret[check the secret of the credential key]
    secret --> publish[run the publish step of the artefact]
    attach --> held[ATTACHED when the host lists the file, else FAILED]
    publish --> published[PUBLISHED with its address]
```

1. **Gather.** `ReleaseHostJob.gather` finds the files that the build steps of the workflow left in the folder that
   `release.artefacts-dir` names, with `<version>` replaced by the version. `ReleaseHostJob.out_dir` gives that folder. The
   job builds nothing itself: the files come from the build the pipeline ran before it, and each file becomes a
   [`ReleaseArtefactRecord`](../../model/module/board/release/artefact/record/record.py) (E-F6-03) in the `BUILT` state.
2. **Attach.** When the job names no artefact (the variable `HSCAFFOLD_RELEASE_ARTEFACT` is not set), `ReleaseHostJob.attach`
   creates the host's release for the tag, with the notes of `docs/releases/v<version>/RELEASE_NOTES.md` as its body and the
   files attached. It then lists the release's files, and each record becomes `ATTACHED` when the host holds its file, or
   `FAILED` when it does not. The files are attached once the release exists, so a file is never published without its tag.
3. **Publish.** When the job names one artefact that the release builds, `ReleaseHostJob.publish` runs
   `ArtefactPublishRun`. The run first checks that the secret of the artefact's credential key is in the environment, and
   refuses to start when it is not (`SEReleaseSecretMissing`); the secret's value is never logged. Then, when the address
   the artefact publishes to is a path or a `file://` address, `ArtefactIndex` (its `FolderIndex`) reads the SHA-256 of each
   file already published under the same name, on the event loop with no thread, and `ArtefactPublication.decide` gives each file one decision.
   For an `http(s)` index or a registry, the engine reads no checksum: it does not know what the host holds, so it runs the
   pack's publish command, and a refusal of that command is reported as `SEReleasePublicationFailed`. The `SKIP` and
   `REFUSE` decisions therefore do not apply to a publication such as PyPI or a container registry:
   - **`SKIP`** when the published file has the same checksum: it is printed as already published, and nothing is sent;
   - **`REFUSE`** when another checksum is published under that name: the run stops with `SEReleasePublicationRefused`, and
     no file is overwritten;
   - **`PUBLISH`** when no file of that name is published yet: the publish step of the artefact runs, and each record
     becomes `PUBLISHED` with its address.
   - **`SKIP`** when the published file has the same checksum: it is printed as already published, and nothing is sent;
   - **`REFUSE`** when another checksum is published under that name: the run stops with `SEReleasePublicationRefused`, and
     no file is overwritten;
   - **`PUBLISH`** when no file of that name is published yet: the publish step of the artefact runs, and each record
     becomes `PUBLISHED` with its address.

   The run publishes only when at least one file is not yet published: an artefact whose every file is already published is
   skipped as a whole. A publish step that fails raises `SEReleasePublicationFailed`.
4. **Checks before the workflow.** On the host, before the release workflow starts, `ReleaseFlow._check_secrets` asks the
   host whether it holds the secret of every credential key that the published artefacts need, named by
   `ArtefactPublication.secret_name`. A missing secret, or a host that cannot say, stops the release with
   `SEReleaseSecretMissing` and nothing is started.
5. **Note and list.** The release's notes are written with the other documents of the release. When the release has a
   definition or built artefacts, `ReleaseNote` adds a table of the artefacts to `docs/releases/v<version>/ARTEFACTS.md`
   (`ReleaseDocuments.artefacts_path`): each file with its checksum and its address, or the target of a file published
   nowhere. The table is written only for a release with a definition or with built files.
6. **Summary.** Before the person confirms a release, and on a dry run, `ReleaseSummary.lines` prints what the release will
   do: each command it runs and, for each artefact, the commands that build and publish it.

**A release that stops.** When a release of the roadmap is started, its definition line is printed at the end, in the form
`<version>  <name>  <state>` (`ReleaseFlow._print_definition`):

- **`released`** when the tag and the documents are made: after a local release written by the person, and after the host
  job's release succeeds;
- **`failed`** when the run failed before its tag, for instance when a suite or a build failed, or when the host's run ended
  with a failure.

The state is never stored: [`ReleaseStateReader`](release/definition/state/state.py) computes it again at each listing
from the tags and the merged work, so a release whose run failed is `reached` or `pending` again, not `failed`. The line is printed for a release of the roadmap only; a release
made by hand has none.

**A publication that is skipped or refused.** A skipped publication is not an error: the job reports it as
`Already published`, and the release goes on. A refused one is, because a file published under the same name with another
checksum must not be silently replaced: the run stops, and the person decides what to do with the file on the host. The
local release does not publish at all; it prints a `Not done: publish <artefact>` line for each artefact that has a publish
step, with the command the person runs.

### The releases of the roadmap

A project may define its releases in the roadmap, optionally: a page of the specifications lists each release with its
version, its name, the step of the roadmap that reaches it and the artefacts it produces
([UC-F6-10](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md),
[E-F6-05](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md)). A project
that defines none keeps the release flow above as it is. The code is in [`release/definition/`](release/definition/), and
the page is the one named by `release.definitions_file` of `harness.yaml`, by default
`docs/specs/00-vision/roadmap/releases.md`.

```mermaid
flowchart TD
    list[hscaffold release --list] --> flow[ReleaseFlow: the listing runs before the agent refusal]
    flow --> show[ReleaseListing.show]
    show --> exists{the page exists?}
    exists -->|no| none[print that no release is defined, exit 0]
    exists -->|yes| rows[ReleasePageFile.rows: the first table with the four columns]
    rows -->|cannot be read| unread[SEReleaseDefinitionPageUnreadable, exit 2]
    rows --> check[ReleaseDefinitionCheck.findings]
    check -->|refusals| refused[print one FAIL line per refusal, exit 1]
    check -->|none| defs[ReleaseDefinitionCheck.definitions]
    defs --> states[ReleaseStateReader.states: released, reached or pending]
    states --> out[print one line per release, exit 0]
```

1. **Read the page.** `ReleasePageFile` reads the page as UTF-8 and takes the first table whose header is `Version`,
   `Name`, `Reached when` and `Artefacts`. Each row below it is one `ReleaseRow`: a line that does not start with `|`
   ends the table, the row under the header holding dashes is skipped, and a missing cell is read as empty. A page that
   is missing is not an error: `exists()` is false and no release is defined. A page that is missing once read, or is
   not UTF-8, raises `SEReleaseDefinitionPageUnreadable`, which exits with code 2. A page with no such table is refused
   by the check.
2. **Check the rows.** `ReleaseDefinitionCheck` refuses, each with its line and the sentence
   `The page defines no release until it is fixed.`:
   - a version that is not `x.y.z`, a version written on several rows, or a version below the one before it (versions are
     compared as numbers);
   - a version at or below the last local tag `v<x.y.z>`, unless its own tag exists;
   - an empty name, or an empty step;
   - a step ID that is not an ID of the roadmap, with up to three closest IDs offered, or a step that mixes kinds;
   - two releases that share one step;
   - an artefact that `release.artefacts` of `harness.yaml` does not declare. The single name `all` or `none` is allowed.

   The steps are read by `ReleaseSteps`: a comma-separated list of one phase (`P3`), one epic (`E10.1`) or several
   tickets (`T4.03, T4.07`). The roadmap IDs come from `BoardOutline`, and the local tags from `ReleaseHistory`.
3. **Define.** When the rows pass, `ReleaseDefinitionCheck.definitions` builds one `ReleaseDefinition` per row, in page
   order. When a row is refused, no definition is built, and the refusals are the only output.
4. **Compute the state.** `ReleaseStateReader` computes each state at each listing, and stores none:
   - **released** when the tag `v<version>` exists locally;
   - **reached** when the step holds tickets and none of them is left open: each is merged on the development branch or
     its issue is closed (`DoneTickets` and the board cache). A step with no ticket is never reached;
   - **pending** otherwise, and the listing names the tickets left.

   A reached release is only proposed: the state never starts, merges, tags or publishes anything
   ([BR-F6-10](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md),
   [D62](../../../../docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md)).
5. **List.** `hscaffold release --list` reaches `ReleaseListing` through `ReleaseFlow.release`, before the refusal for
   an agent, so an agent may list the releases. It prints one line per release: the version, the name, the step, the
   artefacts (`all` when none is named) and the state, and for a pending release `left:` with its tickets. It reads
   local data only, and its exit code is:

   | Exit code | When |
   | --- | --- |
   | 0 | No page is defined, or the page is valid and every release is printed |
   | 1 | The page is refused: one `FAIL` line per refusal, then the sentence that no release is defined until it is fixed |
   | 2 | The page cannot be read: `SEReleaseDefinitionPageUnreadable` |

   **The choice.** `ReleaseChoice.choose` picks the release a run makes ([UC-F6-11](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md)).
   With no version given, it proposes the first release that is reached and not released. A release asked for whose step is
   not reached is refused with `SEReleaseNotReached`, and a release asked for while an earlier reached or failed one of the
   page is not released yet is refused with `SEReleaseOutOfOrder`, so the releases of the page are made in their order.
   A release builds the artefacts its definition names: `ReleaseChoice.artefact_names` gives every artefact declared when
   the definition names none (or `all`), the names given, nothing for `none`, and every artefact declared for a release by hand.

   **Note:** `hscaffold spec check` runs the same `ReleaseDefinitionCheck` through
   [`SpecReleaseCheck`](../spec/check/structure/release/release.py), so the two commands refuse the same rows.

### How the board is shown

`hscaffold board` shows the board of the roadmap in the terminal (UC-F6-03, S-F6-01). The flow is [`BoardView`](view/view.py),
and it reads the roadmap, the cache and, with `--sync` only, the board tool. It writes nothing that is tracked
(BR-F6-02).

```mermaid
flowchart TD
    command["hscaffold board, with --sync, --phase or --json"] --> view[BoardView.show]
    view --> outline[BoardOutline: the phases, epics and tickets of the roadmap]
    view --> cache[BoardCacheFile: the cache in the Git folder]
    view -->|--sync only| sync[BoardSync: the tool's columns, written to the cache]
    view --> states[TicketStateReader: a BoardStates, the column of each ticket]
    states -->|no tool or no cache entry| files[The files and the repository]
    view --> links[TicketLinkReader: a LinkReading, branch, worktree and pull request]
    links -->|a code host is set up| host[GitHostAdapter: the pull request and its failed checks]
    view --> advice[BoardAdvice: at most three lines]
    view --> screen[BoardScreenBuilder: the phase blocks]
    states --> screen
    links --> screen
    screen --> printed[BoardScreenView: the screen in the terminal]
    screen -->|--json| json[BoardScreen as kebab-case JSON]
```

**How it runs, step by step:**

1. **The roadmap.** `BoardOutline` reads the phase pages and the ticket graph. With no phase page the screen is empty
   and the command exits `0`. A malformed roadmap prints the error and exits `1`.
2. **The cache.** `BoardCacheFile` reads the cache, `<git-dir>/hscaffold/board-items.json`, which is never tracked. The
   age of the screen is the age of that file. When the cache has entries, their columns are used.
3. **The sync, the only write.** With `--sync` and a configured board tool, `BoardSync` reads the tool and rewrites the
   cache in the Git folder (BR-F6-02). Without `--sync` the tool is never built or called (NFR-PERF-06). When the tool
   cannot be read, the cache is shown and the screen is marked as not read.
4. **The columns from the files (BR-F6-06).** With no tool, or no cache entry for a ticket, `TicketStateReader` gives a
   `BoardStates`, one entry per ticket, with the first column that holds: **Done** when the ticket is merged; **In review** when its run is finished or complete;
   **Running** when a run has started; **Planned** when a plan file exists; **Ready** when every ticket it waits for is
   merged or finished; otherwise **Backlog**.
5. **The links.** `TicketLinkReader` gives a `LinkReading`, one link per ticket with its warnings, and finds the branch and worktree of each ticket in Git. A project with a code host
   asks the [Git host adapter](../../extension/adapter/git/host.py) for the pull request and its failed checks. When the
   host is down, the cell is **unknown** and the screen says so. On plain Git there is no host, so the cell is
   **plain-git** and the branch is shown, with no call made.
6. **The advice.** `BoardAdvice` writes at most three lines, after the screen: the Ready tickets that the start rule
   accepts, with the command to plan the first of them (BR-F5-08); the tickets in review whose checks failed; and the
   merged tickets whose worktree is still there, with the command to free them.
7. **The options.** `--phase` shows only one phase, and an unknown phase prints its line and exits `2`. `--json` prints
   the screen as the document described in [the model README](../../model/module/board/README.md), in place of the
   terminal screen.

**The states of the screen** (S-F6-01):

| State | When | What is shown |
| --- | --- | --- |
| Loading | `--sync` reads the tool | The line `Syncing the board with <tool>...`, then the screen |
| Empty | The roadmap has no phase page | The line that says to add one, then `hscaffold board create` |
| Partial | The tool or the host cannot be read | The cache with its age, a warning, and `PR unknown` in the cells |
| Error | No cache, no tool and no roadmap | The line that the board cannot be read, and exit `1` |

> [!NOTE]
> The classes are in [`view/`](view/): `BoardView` in `view.py`, the state, link, sync, advice and screen builders in
> their sub-folders. The state and link readers return the models `BoardStates` and `LinkReading` of
> [the model README](../../model/module/board/README.md), never a dictionary: the screen builder reads them through
> `state_of`, `link_of` and `ticket_ids`, and a blocker is listed while its `state_of` is not done. The terminal screen is printed by `BoardScreenView` in
> [`core/terminal/output/view/board/`](../../core/terminal/output/view/board/board.py).

### How the team screen is built

`hscaffold board --team` shows who works on what (UC-F9-07, S-F9-01). `--person <id>` shows one person and implies
`--team`. The flow is [`TeamActivityView`](activity/activity.py). It reuses the board for everything the board already
reads, so the two screens never disagree about a ticket's column. It writes nothing that is tracked: nothing is claimed,
moved or approved (BR-F6-02).

```mermaid
flowchart TD
    command["hscaffold board, with --team, --person, --sync, --phase or --json"] --> entry[TeamActivityView.entry]
    entry -->|no --team and no --person| board[BoardView.entry: the board, as before]
    entry -->|--team or --person| show[TeamActivityView.show]
    show -->|no team section in harness.yaml| board
    show -->|unknown person| refused["The line No person, exit 2"]
    show --> screen[BoardView.screen: the board screen, read but not printed]
    screen -->|no cache and no tool| failed["The line the board cannot be read, exit 1"]
    show --> people[ActivityScreenBuilder.people: one block per active person]
    show --> approvals[WaitingApprovals.lines: the plans and pushes awaiting an approval]
    show --> start[UnclaimedTickets.tickets: Ready, unassigned, accepted by the start rule]
    people --> model[ActivityScreen]
    approvals --> model
    start --> model
    model -->|--json| json[ActivityScreen as kebab-case JSON]
    model -->|otherwise| printed[ActivityScreenView: rich, plain or narrow]
```

**How it runs, step by step:**

1. **The options.** `TeamActivityView.entry` is called by the command. Without `--team` and `--person` the board is shown
   as before, through `BoardView.entry`. A project with no `team` section in `harness.yaml` gets the board and the line
   that no people are named.
2. **The screen.** `show` calls `BoardView.screen()`, which reads the roadmap, the cache or the tool, the links and the
   advice, and builds the board screen without printing it. `--sync` and `--phase` mean the same as for the board. With
   neither the cache nor the tool, the error line is printed and the command exits `1`.
3. **The people.** `ActivityScreenBuilder.people` takes the live claims of the `ClaimRegister`, skips the done tickets,
   and makes one block per active person, in the order of `team.people`. Each ticket carries the age of its claim. The
   idle time left is shown only for a claim that can go idle: not in review, with no pull request, with the idle rule on,
   and after half of the idle days have passed
   ([BR-F9-07](../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md)).
   A claim held by an account that is no active person goes to the unknown lines, with its account
   ([BR-F9-01](../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md)).
4. **The approvals.** `WaitingApprovals.lines` reads the plan file of each ticket that is not done. An unapproved plan
   waits for a plan approval. An approved plan whose push line says it awaits a code review waits for a push approval.
   The roles that may approve come from `team.approvers`, and the active people who hold one of them are listed
   ([BR-F9-02](../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)).
   The reader never looks at who runs the command.
5. **The unclaimed tickets.** `UnclaimedTickets.tickets` lists the Ready tickets with no assignee that the start rule
   accepts. The rule is built from a copy of the configuration with no team, so the team condition is dropped and the
   rule judges without writing anything
   ([BR-F9-04](../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md)).
6. **The output.** The steps above build an `ActivityScreen`. `--json` prints it as kebab-case JSON. Otherwise
   `ActivityScreenView` prints it, in the rich, plain or narrow form described in
   [the terminal README](../../core/terminal/README.md). The command exits `0` once the screen is printed.

> [!NOTE]
> The classes are in [`activity/`](activity/): `TeamActivityView` in `activity.py`, the builder in
> [`activity/screen/`](activity/screen/screen.py), the approvals in [`activity/approval/`](activity/approval/approval.py)
> and the unclaimed tickets in [`activity/start/`](activity/start/start.py). They return the models of
> [the model README](../../model/module/board/README.md), never a dictionary.

### How a babysitting round works

`BoardWatch` runs the round of `hscaffold board babysit`, which the scheduled task of the app calls once an hour at
most. `hscaffold board watch` runs the same reads and prints the table, but classifies nothing and starts nothing
(UC-F6-08, alternative flow A1). A plain Git host has no pull request, so the round says so and ends.

```mermaid
flowchart TD
    start[BoardWatch: babysit or watch] --> plain{Plain Git?}
    plain -->|yes| none[Say so and exit with success]
    plain -->|no| read[HostReading: login, open pull requests, new comments]
    read -->|credential refused| refused[Name the credential, exit with failure]
    read -->|host unreachable| last[Last watches, notice at most once an hour, exit with failure]
    read --> stored[PullRequestWatchFile: stored watches, broken ones set aside]
    stored --> closed[Remove the watches of merged or closed pull requests]
    closed --> each[Each open pull request]
    each --> status[WatchStatus and CommentRecorder: CI, review, merge, comments sorted by author]
    status --> qualify{Draft, no ticket or not the persons ticket?}
    qualify -->|yes| held[Comments held with their reason]
    qualify -->|no| judge[CommentJudge: count, classifier, bounds 1, 3 and 4]
    judge --> simple{Every pending comment simple?}
    simple -->|no| write[Write the watch file]
    simple -->|yes| gate[FixRoundGate: open the round at plan approval]
    gate --> write
    held --> write
    write --> notify[WatchNotices: once for each new moment]
    notify --> table[WatchTablePrinter: the table, or JSON]
```

1. **Read the host.** `HostReading` reads the account the engine uses, then every open pull request in full, then the
   comments of each. A comment is asked for only since the watch was last written, unless a comment of that pull
   request still waits for its judgement: the body of a comment is never kept, so every comment is then read again.
   A degraded answer of the host raises `SEWatchHostUnreachable`, and the table is shown with the last watches.
2. **Restore the watches.** `PullRequestWatchFile` reads `<git-dir>/hscaffold/watch/<number>.json` for each number. A file
   that does not load is set aside and named in the table, and its pull request is read again from the host.
   The watches of the pull requests that are no longer open are removed, and the table lists them as closed.
3. **Build the status.** `WatchStatus` turns each pull request into its CI state and the names of its failed checks, its
   review decision, and its merge status, which names the first thing that holds it: conflicts, a branch behind its base,
   checks not passed, a missing approval, or no automerge. The ticket is read from the head branch by `BranchTicket`.
4. **Sort and record the comments.** `CommentRecorder` merges the comments of the host with those of the watch, by id and
   by the SHA-256 of the body ([Comments and authors](#comments-and-authors)). A comment of an allowed author that was
   still pending and whose author is no longer allowed is reported.
5. **Qualify the pull request.** `_blocker` holds a draft, a pull request with no ticket, and one whose ticket is not
   claimed by the person of the account. The held comments keep their reason, and the round writes them as they are.
6. **Judge the comments.** `CommentJudge` takes the pending comments of a qualifying pull request. Beyond the count
   `max-comments`, a comment is reported with `too-many-comments`. Each other comment goes to the classifier, then to the
   bounds ([The classifier and the bounds](#the-classifier-and-the-bounds)).
7. **Open the round.** When the watch has no round yet, every pending allowed comment is `simple` and no allowed comment is
   judged `not-simple`, `_round` asks the gate to open a round with those comments, and marks them `planned`. An allowed
   comment judged not simple, a reported one included, holds every round of the pull request until it is edited. A round
   that is held is named in the table.
8. **Write and notify.** Each watch is written to its file. `WatchNotices` then tells the person once for each new moment:
   a plan that waits for approval, a failing check on a head commit, and the comments reported. The comments are
   reported once for each new set, keyed by their ids and the SHA-256 of their bodies, and no comment text is sent.
9. **Show the table.** `WatchTablePrinter` prints one line per pull request, then the rounds that wait for the person,
   then the comments reported, with their author and reason. The `--json` option prints the same table.

Each step writes nothing on the host. The round ends with `SUCCESS`, or `FAILURE` when the host could not be read, and a
credential that is missing or refused is named by its command, never its value.

### How the scheduled babysit task is given

`BoardSchedule` ([`schedule.py`](schedule/schedule.py)) gives the person the scheduled task that runs
`hscaffold board babysit` once an hour, on weekdays, in each chosen AI coding tool that names a scheduler (REQ-T13-12,
UC-F6-08). It reads the chosen tools of the project's `harness.yaml` and the data of the task in the `board-schedule`
section of `app.yaml`, which [`BoardScheduleCatalogSection`](schedule/catalog/catalog.py) reads and validates. For each
tool with a scheduler it builds one guide: the tool, the scheduler, the task's name and prompt, the project's folder, the
schedule, the permission prompts of the first run, and the steps of the desktop app. The guide also says which commands
may be always allowed: `hscaffold board watch` and `hscaffold doctor`, which only read, and never `hscaffold` as a
whole.

The task runs in the project's folder, not in an app worktree, because the engine makes its own worktrees. A tool with
no scheduler gives no guide, and when no chosen tool names one, the command refuses and names the `board-babysit` skill
to call by hand.

**No scheduler file is written, no process is started and no scheduler API is called.** The person creates the task in
the app. A cloud task is refused: a cloud run starts from a fresh clone, without the person's credentials or the engine,
so `BoardSchedule` refuses it with the reason of the catalogue. [`ScheduledMark`](mark/mark.py) marks the runs that a
scheduler starts, and [the rule module](../rule/README.md) reads that mark.

```mermaid
flowchart TD
    cmd[hscaffold board schedule --tool --cloud] --> cloud{--cloud?}
    cloud -->|yes| refuse[SEScheduleCloudRefusedError: the reason, exit with failure]
    cloud -->|no| tools[Chosen AI tools of harness.yaml]
    tools --> sched{Names a scheduler?}
    sched -->|none| none[SEScheduleNoSchedulerError: call board-babysit by hand]
    sched -->|yes| guide[ScheduleGuide per tool, from the board-schedule section]
    guide --> print[Print the guide, no file written, no API called]
```

### The scheduled mark

`ScheduledMark` ([`mark/mark.py`](mark/mark.py)) is the mark of a run that a scheduler starts. The run sets
`HSCAFFOLD_SCHEDULED`, and any value that is not blank marks it, so a doubtful run is refused the actions reserved to a
person. `apply()` gives the run the agent mark `HSCAFFOLD_AGENT=scheduled` unless an agent mark is already set. The
root callback of the command calls it on every invocation, and the git guard reads it under the rule module
(REQ-T08-08). No value of the environment is logged.

### Comments and authors

`CommentSorter` tells the engine's own answers from the others, and the allowed authors from the rest (BR-F6-08):

- **Own answers are recorded, never judged.** A comment of an allowed author whose body holds the marker `own-marker`
  of the catalogue is an answer the engine posted. It is recorded with the verdict `own` and the outcome `answered`, and
  is not judged.
- **An author is allowed** when the account is an active person of `team.people`, or a bot listed in
  `board.watch.review-bots`. Any other author is `not-allowed`, and its comment is reported, never fixed.
- **Bodies are not kept.** `WatchedComment` keeps the SHA-256 of the body, so that a comment edited after its judgement
  is judged again, and the text itself is never written to a file.

### The classifier and the bounds

`CommentClassifier` is a read-only agent, started through the one path of one-off agent calls in a throwaway worktree
of the checkout. The brief holds the comment's text as untrusted data, and the agent answers `simple` or `not-simple`
with a reason, as a typed `CommentClassification`. A failed call, or a missing answer, makes the comment `not-simple`
with the reason `classifier-failed`. When the credit check holds the call, the comment stays `pending` and the next round
classifies it.

`CommentBounds` applies the catalogue's deterministic bounds to each `simple` answer, in this order, and the first one
that fails is the reason:

| Bound | Rule | Reason when it fails |
| --- | --- | --- |
| Diff unreadable | `PullRequestFiles` could not list the files of the pull request | `diff-unreadable` |
| 1, the target | The comment names exactly one file of the diff, as a full path | `not-on-the-diff` |
| 3, protected files | The file matches `protected-paths` or `protected-names` | `protected-file` |
| 4, reserved actions | The comment asks for one of the `reserved-words` | `reserved-action` |

`PullRequestFiles` reads the files a pull request changes, between the base branch and the head commit, from the local
repository. It chooses the base reference on the remote when it exists, and returns nothing when the diff cannot be
read, so that the bound of the unreadable diff applies.

### How a fix round works

`BoardBabysit` runs the watch round, then `FixRounds.advance`, which moves every fix round of the watched pull requests
from gate to gate ([UC-F6-09](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md), [BR-F6-09](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md)). A round starts from the comments the classifier called simple and the bounds
accepted. It writes its plan into the ticket's plan, waits for the person at each gate, builds the fix, measures it,
has the QA fleet judge the build, and pushes it under the lease it read. Each round is a `RoundGate`: `plan-approval`,
`running`, `qa-fleet`, `code-review`, `pushing` or `stopped`, and the watch file keeps it between two runs.

```mermaid
flowchart TD
    plan[FixPlanGate: write the fix plan] --> answer{Plan approved?}
    answer -->|waiting| waitplan[Round waits at plan-approval]
    answer -->|declined| declined[Comments declined and reported]
    answer -->|approved| build[RoundGate running: FixBuild and FixDiffMeasure]
    build -->|build fails| stopped[Round stopped with its reason]
    build -->|diff past the bounds| dropped[Fix dropped, comments not-simple]
    build -->|diff within the bounds| qa[RoundGate qa-fleet: FleetRoundQa verdict]
    qa -->|not passed| stopped
    qa -->|passed| review{Push approved?}
    review -->|waiting| waitreview[Round waits at code-review]
    review -->|declined| declined
    review -->|approved| push[RoundGate pushing: RoundPush under the lease]
    push -->|branch moved or push refused| held[Nothing overwritten, next run reads it again]
    push -->|pushed| reply[RoundAnswers: one marked answer per comment]
```

- **The plan gate.** `FixPlanGate` writes the round's plan through `FixPlanWriter` into the ticket's plan: two tasks per
  comment, a test-writer task that owns the tests, then an implementer task that owns the comment's file and depends on
  it. Each carries the comment's file and line and the files of the pull request and their tests. The round waits at `plan-approval` until `TicketGates` finds the person's approval on the plan, or the person
  answers `RoundApproval`. No agent approves a plan.
- **The build and the bounds.** `FixBuild` runs the ticket's own flow on the fix. `FixDiffMeasure` counts the files and
  the lines of the diff, reading `max-files` and `max-lines` of `board.watch`. Past a bound, the fix is dropped and its
  comments become `not-simple`, reported with the reason.
- **The QA fleet.** `FleetRoundQa` gives the verdict of the fleet on the built commit. A project with no fleet set up
  stops the round with the reason that the QA fleet is needed, before any push question is asked.
- **The code review.** `TicketGates` only reads the push line of the ticket, or sets it to await the code review. The
  round is moved to `pushing` once the person has approved the push.
- **The push.** `RoundPush` commits one fix-up commit of the ticket's own files and pushes it to the pull request's
  branch. The head the round read is the lease: a head that moved, a pull request merged or closed, or a refused push
  stops the push, and nothing is overwritten. The pull request is never merged here.
- **The answers.** `RoundAnswers` posts one reply per comment of a pushed fix, carrying the own marker of the catalogue
  and the commit. A comment already answered with the marker is not answered again, and no thread is resolved.
- **Notices and clean-up.** `RoundNotices` tells the person when a fix waits for its review and when it is pushed.
  `RoundWorktrees` removes the worktrees of a round that is dropped, or whose pull request was merged or closed.

The port of a round's gate is `FixRoundGate` of [`watch/fix/`](watch/fix/fix.py). The implementation that
`BoardBabysit` gives the watch is `FixPlanGate` of the babysit package. The earlier `PlanApprovalGate` of
[`watch/fix/wait/`](watch/fix/wait/wait.py) only records a round that waits, and the table shows it.

### The gate answers and the bounds

The gate answers of the person are `GateAnswer` records, one per pull request and gate, and the bounds of a fix are
read by `FixDiff`: the models are described in [`model/module/board/`](../../model/module/board/README.md).
A question that nobody answers keeps its round waiting, and the next run asks again, with no second notification
([UC-F6-09](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md), alternative flow A5).

### The babysit package

The fix round is built from the classes of [`babysit/`](babysit/), each one in its own folder:

| Class | Module | Does |
| --- | --- | --- |
| `BoardBabysit` | [`babysit/babysit.py`](babysit/babysit.py) | Runs the watch round, then moves the fix rounds, for `hscaffold board babysit` |
| `FixRounds` | [`babysit/round/round.py`](babysit/round/round.py) | Moves every round from gate to gate, drops the rounds of closed pull requests, and reports the held ones |
| `FixPlanGate` | [`babysit/plan/plan.py`](babysit/plan/plan.py) | Opens a round by writing its plan, which waits for the person's approval |
| `FixPlanWriter` | [`babysit/plan/writer/writer.py`](babysit/plan/writer/writer.py) | Writes the plan of a round into the ticket's plan, and reads back the files it owns |
| `TicketGates` | [`babysit/gate/gate.py`](babysit/gate/gate.py) | The person's gates of one ticket: the plan, the review and the push |
| `RoundApproval` | [`babysit/approval/approval.py`](babysit/approval/approval.py) | Asks the person at a gate, in one answer for all the pull requests or one by one |
| `FixBuild` | [`babysit/build/build.py`](babysit/build/build.py) | Builds the fix through the ticket's own flow |
| `FixDiffMeasure` | [`babysit/bound/bound.py`](babysit/bound/bound.py) | Measures the diff of a fix and compares it with the bounds |
| `RoundQa` | [`babysit/qa/qa.py`](babysit/qa/qa.py) | The QA part of a round: the verdict on the commit built |
| `FleetRoundQa` | [`babysit/qa/fleet/fleet.py`](babysit/qa/fleet/fleet.py) | The verdict of the QA fleet, and the reason of a round it does not pass |
| `RoundPush` | [`babysit/push/push.py`](babysit/push/push.py) | Pushes the fix under the lease its round read |
| `RoundAnswers` | [`babysit/answer/answer.py`](babysit/answer/answer.py) | Answers each comment of a pushed fix once, with the marker |
| `RoundNotices` | [`babysit/notice/notice.py`](babysit/notice/notice.py) | Tells the person when a fix waits for its review, and when it is pushed |
| `RoundWorktrees` | [`babysit/clean/clean.py`](babysit/clean/clean.py) | Removes the worktrees of a round |
| `SEBabysitError` and its subclasses | [`babysit/exception/babysit_errors.py`](babysit/exception/babysit_errors.py) | The answer that failed, the branch that moved, the pull request closed and the push that failed |

### The watch files

`PullRequestWatchFile` writes each watch of a pull request as one JSON file in `<git-dir>/hscaffold/watch/`, through a
temporary file that replaces it, and reads them back as `PullRequestWatch` models. The folder is untracked: nothing of
it enters a commit, so a clone or a checkout that is removed takes its watches with it, and the next round reads the
host again.

### The status and the table

`WatchTablePrinter` writes the table as plain lines: the number, ticket, CI, review and merge status of each pull
request, its comments grouped by outcome, the rounds that wait for the person, and the comments reported. It replaces
the characters that the console cannot print, and `print_json` writes the same `WatchTable` with its keys in kebab
case. The table is the answer of the round, and the models are described in
[`model/module/board/watch/`](../../model/module/board/watch/).

## 🕸️ Code graph

![graphify graph of this folder](.graphify/graph.svg)

The graph draws the classes of the folder and their calls. A node is a class or a function, an edge a call or a
reference. The most connected nodes are the ones the rest of the folder depends on, as the command prints them.

The command that redraws it: `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/board`.

## 📁 Structure

```text
board/
├── .graphify/         # The graph of this folder
├── activity/          # Who works on what, the flow of board --team
│   ├── approval/      # WaitingApprovals: the plans and pushes awaiting an approval, with who may give it
│   ├── screen/        # ActivityScreenBuilder: the claimed tickets grouped by active person
│   ├── start/         # UnclaimedTickets: the Ready tickets with no assignee that the start rule accepts
│   └── activity.py    # TeamActivityView: the flow behind board --team and --person
├── babysit/           # The babysitting run and its fix rounds: the gates, the push and the answers
│   ├── answer/        # RoundAnswers: one marked answer per comment of a pushed fix
│   ├── approval/      # RoundApproval: asks the person at a gate
│   ├── babysit.py     # BoardBabysit: the watch round, then the fix rounds
│   ├── bound/         # FixDiffMeasure: the diff of a fix against the bounds
│   ├── build/         # FixBuild: builds a fix through the ticket's flow
│   ├── clean/         # RoundWorktrees: removes the worktrees of a round
│   ├── exception/     # The SEBabysit errors
│   ├── gate/          # TicketGates: the person's gates of one ticket
│   ├── notice/        # RoundNotices: tells the person of a fix to review or pushed
│   ├── plan/          # FixPlanGate and FixPlanWriter: the plan of a fix round
│   ├── push/          # RoundPush: pushes a fix under the lease its round read
│   ├── qa/            # RoundQa and FleetRoundQa: the QA fleet's verdict on a fix
│   └── round/         # FixRounds: moves every round from gate to gate
├── branch/            # The branch verdicts and the prune, one entity per folder
│   ├── backup/        # BranchBackup: the bundle written before a deletion
│   ├── exception/     # The SEBranch errors of the branch verdicts
│   ├── judge/         # BranchJudge: one verdict per branch
│   ├── listing/       # BranchListing: the verdicts of every branch, printed by branches
│   ├── prune/         # BranchPrune: the deletions, after the backup
│   ├── rebase/        # BranchRebase: the live branches, rebased locally
│   ├── repository/    # BranchRepository: the Git reads and writes of the branches
│   ├── survey/        # BranchSurvey: the base, the branches and their verdicts
│   ├── table/         # BranchTable: one row per branch, in the terminal
│   └── ticket/        # BranchTicket: the ticket ids of names and subjects
├── board/             # The board of the roadmap, its creation and its tracked file
│   ├── creation/      # BoardCreation: the items created on the tool, each recorded at once
│   ├── exception/     # The SEBoardCreation errors
│   ├── file/          # BoardFile: .hscaffold/board.json, read and written
│   └── outline/       # BoardOutline: the phases, epics and tickets of the roadmap, in order
├── claim/             # The claims of tickets: take, hand over, release and release when idle
│   ├── conflict/      # ClaimConflictScreen: the screen of a refused claim
│   ├── exception/     # The SEClaim errors
│   ├── file/          # ClaimFile: the untracked claims file in the Git folder, read and written
│   ├── idle/          # IdleClaim: the idle rule of a claim (BR-F9-07)
│   ├── item/          # ClaimItem: the assignee of a board item, through the adapter, read back
│   ├── person/        # Claimant: the verified person who claims, and who may take over
│   └── claim.py       # TicketClaim: take, hand over, release and release when idle
├── exception/         # The SEBoard errors
├── column/            # The columns of the ticket states and the column of an epic or a phase
│   ├── parent/        # ParentColumn: the state of an epic or a phase, from its children
│   └── column.py      # BoardColumn: the column of each state, from project-management.columns
├── flow.py            # BoardFlow: the project root and its harness.yaml, shared by the commands
├── issue/             # The customer issues: their forms, their filing and their approval label
│   ├── approval/      # IssueApproval: the approval label, removed by a person only
│   ├── exception/     # The SEIssue errors: filing failed or unavailable
│   ├── filing/        # CustomerIssueFiling: the issue on the host, then the first column
│   └── form/          # IssueFormRender: the issue forms rendered from the host's templates
├── move/              # The move of a card as its ticket progresses, and the untracked board cache
│   ├── cache/         # BoardCacheFile: the untracked cache of the items and their columns
│   ├── closing/       # BoardClosing: the items, epics, phases and milestones closed on Done
│   ├── exception/     # The SEBoardMove errors
│   ├── pace/          # WritePace: the spacing of the card writes, no limit unless one is given
│   ├── parent/        # ParentMove: the epic and the phase follow their children
│   ├── replay/        # PendingReplay: the moves kept pending while the tool was down
│   ├── waiting/       # WaitingMove: the Backlog tickets whose prerequisites are Done move to Ready
│   └── move.py        # BoardMove: the one call each ticket command makes, step(ticket_id, TicketStep)
├── publication/       # The publication of a branch with its automerge pull request
│   ├── branch/        # PublicationBranch: the GitFlow rule of the branch, its base and its refusals
│   ├── exception/     # The SEPublication errors
│   └── publication.py # BranchPublication: push, pull request, automerge label and automerge
├── release/           # ReleaseFlow: the release, its suites, its reports and its documents, one entity per folder
│   ├── artefact/      # ArtefactSteps, ArtefactArchive, ArtefactChecksums, ArtefactOutputs and ArtefactVersionCheck:
│                      # the version, the builds, the archives, the checks and the checksums of a release
│   └── definition/    # ReleasePageFile, ReleaseDefinitionCheck, ReleaseSteps, ReleaseStateReader and ReleaseListing:
│                      # the releases page of the roadmap, its check, its states and hscaffold release --list
├── sync/              # BoardSync: the whole board recomputed from the repository, for hscaffold board sync
│   ├── card/          # CardAlignment: each card moved to its target column, paced by WritePace
│   ├── exception/     # The SEBoardSync errors
│   ├── state/         # TicketStates: the column of each ticket, recomputed from the repository
│   └── sync.py        # BoardSync: read the tool once, align, close and rebuild the cache
├── view/              # The board in the terminal: BoardView, one entity per folder
│   ├── advice/        # BoardAdvice: the advice lines under the screen, at most three
│   ├── link/          # TicketLinkReader: a LinkReading, the branch, worktree and pull request of each ticket
│   ├── screen/        # BoardScreenBuilder: the phase blocks of the screen
│   ├── state/         # TicketStateReader: a BoardStates, the column of each ticket, from the cache or the files
│   ├── sync/          # BoardSync: reads the tool and rewrites the cache, the only write
│   └── view.py        # BoardView: the flow of hscaffold board
├── watch/             # The pull request watch: the babysitting round and the status, one entity per folder
│   ├── bound/         # CommentBounds: the deterministic bounds of a simple comment
│   ├── catalog/       # BoardWatchCatalogSection: the watch's data, read from app.yaml
│   ├── classifier/    # CommentClassifier: the read-only agent that says whether a comment is simple
│   ├── diff/          # PullRequestFiles: the files a pull request changes
│   ├── exception/     # The SEWatch errors
│   ├── fix/           # FixRoundGate: the gate that opens a fix round
│   │   └── wait/      # PlanApprovalGate: a round that waits for its plan approval
│   ├── host/          # HostReading: the reads of the Git host
│   ├── judge/         # CommentJudge: the judgement of the comments of a qualifying pull request
│   ├── notice/        # WatchNotices: the notifications of the watch
│   ├── record/        # CommentRecorder: merges the host's comments into the watch
│   ├── sort/          # CommentSorter: the authors of the comments
│   ├── status/        # WatchStatus: the CI, review and merge status of a pull request
│   ├── store/         # PullRequestWatchFile: the untracked watch files
│   ├── table/         # WatchTablePrinter: the table of the watched pull requests
│   └── watch.py       # BoardWatch: the babysitting round and the status
├── README.md          # This page
└── __init__.py        # The package
```

## 🧪 Testing

The tests of the folder are in `tests/module/board/`, mirroring its tree (`board/`, `branch/`, `claim/`, `issue/`,
`publication/`, `release/`, `move/` and `sync/`). The test of the `board publish` command is in `tests/command/board/publish/`, and the test of `board sync` is in `tests/command/board/sync/`. The waiting moves are tested in `tests/module/board/move/move/waiting/` and `tests/module/board/move/waiting/`, and the pace in `tests/module/board/move/pace/`. They
run with:

```bash
uv run pytest tests/module/board -n 2
```

## 📖 Related documentation

- [P6, board, GitFlow and release](../../../../docs/specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md) and
  [F6, board, GitFlow and release](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/README.md).
- [E-F6-02, the branch verdict](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md),
  [REQ-T03-05, plain Git with the hosting features off](../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)
  and [BR-F6-01, long-lived branches change only through pull requests](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md).
- [I-T04-01, the project-management adapter interface](../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
  and [I-T03-01, the Git host adapter interface](../../../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md).
- [The modules](../README.md), [the ticket module](../ticket/README.md) and
  [the repository layout](../../../../docs/specs/03-technical/repository-layout.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
