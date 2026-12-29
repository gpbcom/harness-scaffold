🏠 [Harness-Scaffold specifications](../../../README.md) › 🎯 [Vision](../../README.md) › 🛣️ [Roadmap](../README.md) › 🗓️ [Phases](README.md) › 🛣️ P6: Board, GitFlow and release

# 🛣️ P6: Board, GitFlow and release

**Status:** ✅ specified

> [!NOTE]
> P6 builds the board on every project-management tool, kept in step with the tickets, GitFlow with automerge pull requests on every Git host, branch verdicts and pruning, the release, the customer issue forms, and the work of several people on one project ([D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md)).
> It builds on the adapters of P4 and the tickets of P5. The QA fleet that files bugs is P8, and the distribution of the engine itself is P9.

## <a id="goal"></a>🎯 Goal

At the end of P6, a [team lead](../../../01-users/personas/u01-team-lead.md) can create the board of the roadmap in GitHub
Projects, Jira or GitLab with one command, watch the cards move as tickets progress, and release a version that reaches
the main branch by itself. A [developer](../../../01-users/personas/u02-developer.md) publishes a branch with its automerge
pull request, and a [product owner](../../../01-users/personas/u05-product-owner.md) sees the board in the terminal. Several people can work on the project at once: the team lead names them and their approval roles, a [developer](../../../01-users/personas/u02-developer.md) claims a ticket from their own machine, and everyone sees who works on what.

- **One board item per phase, epic and ticket**, created from the roadmap's files on the configured
  project-management tool ([BR-F6-05](../../../02-functional/f06-board-gitflow-and-release/README.md), [T4](../../../03-technical/t04-project-management-adapters/README.md)).
- **Columns map to each tool's own states**, as `harness.yaml` says
  ([BR-F6-06](../../../02-functional/f06-board-gitflow-and-release/README.md), [REQ-T04-05](../../../03-technical/t04-project-management-adapters/README.md)).
- **Moving a card never changes a tracked file** ([BR-F6-02](../../../02-functional/f06-board-gitflow-and-release/README.md)).
- **Long-lived branches change only through pull requests**, and a branch is published with its automerge pull request
  on GitHub, GitLab or Bitbucket ([BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/README.md), [D5](../../../06-decisions/product/d5-git-hosts-of-the-first-release.md)).
- **A branch lives as long as its work.** Each branch has one verdict, and only a backed-up branch is deleted
  ([BR-F6-04](../../../02-functional/f06-board-gitflow-and-release/README.md)).
- **A release reaches the main branch by itself**: every suite runs, the changelog and notes are written, and the
  release is merged, tagged and published ([BR-F6-03](../../../02-functional/f06-board-gitflow-and-release/README.md)).
- **Customers report issues through forms** that wait for a maintainer's approval label.
- **People and their approval roles are named in the shared configuration**, matched to their Git host accounts ([UC-F9-01](../../../02-functional/f09-team-collaboration/README.md), [D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md), [E-F9-01](../../../02-functional/f09-team-collaboration/README.md)).
- **One person per ticket.** A claim is made on the board item, and is released when the ticket is done, handed over or left idle ([BR-F9-01](../../../02-functional/f09-team-collaboration/README.md), [BR-F9-07](../../../02-functional/f09-team-collaboration/README.md)).
- **The start rule holds across every person's open tickets and pull requests**, read through the adapters ([BR-F9-04](../../../02-functional/f09-team-collaboration/README.md)).
- **An approval is given only by the people named for it**, and records who gave it and when ([BR-F9-02](../../../02-functional/f09-team-collaboration/README.md), [BR-F9-03](../../../02-functional/f09-team-collaboration/README.md)).
- **Everyone sees who works on what** ([S-F9-01](../../../02-functional/f09-team-collaboration/README.md)), and the shared configuration changes only through a pull request while each person keeps their own credentials and settings ([BR-F9-05](../../../02-functional/f09-team-collaboration/README.md), [BR-F9-06](../../../02-functional/f09-team-collaboration/README.md)).
- **A card move updates the tickets that waited on it**, paced under the tracker's write limits ([BR-F6-07](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md)), and open pull requests are rebased after a merge ([REQ-T03-06](../../../03-technical/t03-git-host-adapters/README.md)).
- **The efficiency report is written per epic** as well as per phase, its levers fed to the next epic ([UC-F7-10](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md)).
- **The person behind an account is verified**, never inferred from `git config`, and P5's claim before a ticket is planned uses it ([D44](../../../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).

## <a id="scope"></a>🧺 Scope

**Capabilities**

- [🧩 F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md)
- [🧩 F9 Team collaboration](../../../02-functional/f09-team-collaboration/README.md), with its decision [D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md)

**Use cases, rules and screens touched**

| Item | What P6 builds | Closed in |
| --- | --- | --- |
| UC-F6-01 ([F6](../../../02-functional/f06-board-gitflow-and-release/README.md)) | Create the board from the roadmap | P6 |
| UC-F6-02 and FL-F6-01 ([F6](../../../02-functional/f06-board-gitflow-and-release/README.md)) | Move a card as its ticket progresses, from Backlog to Done | P6 |
| UC-F6-03 and S-F6-01 ([F6](../../../02-functional/f06-board-gitflow-and-release/README.md)) | Show the board in the terminal | P6 |
| UC-F6-04 ([F6](../../../02-functional/f06-board-gitflow-and-release/README.md)) | Publish a branch with its automerge pull request | P6 |
| UC-F6-05 and E-F6-02 ([F6](../../../02-functional/f06-board-gitflow-and-release/README.md)) | Give each branch its verdict and prune | P6 |
| UC-F6-06, FL-F6-02 and E-F6-03 ([F6](../../../02-functional/f06-board-gitflow-and-release/README.md)) | Release a version | P6 |
| UC-F6-07 ([F6](../../../02-functional/f06-board-gitflow-and-release/README.md)) | Report a customer issue | P6 |
| BR-F6-01 to BR-F6-06 and E-F6-01 ([F6](../../../02-functional/f06-board-gitflow-and-release/README.md)) | Each business rule, enforced by the engine and checked by a test | P6 |
| REQ-T04-05 ([T4](../../../03-technical/t04-project-management-adapters/README.md)) | The columns mapped in `harness.yaml`, read by every adapter | P6 |
| REQ-T03-01 ([T3](../../../03-technical/t03-git-host-adapters/README.md)) | The Git host interface used for GitFlow, with no change to it | P4 |
| REQ-T08-04 ([T8](../../../03-technical/t08-credentials-and-safety/README.md)) | The release and the merge stay actions of the workflow on the host, never of an agent | P6 |
| UC-F9-01 ([F9](../../../02-functional/f09-team-collaboration/README.md)) | Name the people of the project and their roles in the shared configuration | P6 (T6.08) |
| UC-F9-02 and FL-F9-02 ([F9](../../../02-functional/f09-team-collaboration/README.md)) | Join a project already on the harness: install, store credentials, `doctor` | P6 (T6.08) |
| UC-F9-03, UC-F9-06 and S-F9-02 ([F9](../../../02-functional/f09-team-collaboration/README.md)) | Claim a ticket, hand it over, and the claim conflict screen | P6 (T6.09) |
| UC-F9-04 and FL-F9-01 ([F9](../../../02-functional/f09-team-collaboration/README.md)) | Run tickets from several machines at once, two people on one phase | P6 (T6.10) |
| UC-F9-05 ([F9](../../../02-functional/f09-team-collaboration/README.md)) | Approve as the person named for it | P6 (T6.11) |
| UC-F9-07 and S-F9-01 ([F9](../../../02-functional/f09-team-collaboration/README.md)) | See everyone's work in progress | P6 (T6.12) |
| UC-F9-08 ([F9](../../../02-functional/f09-team-collaboration/README.md)) | Change the shared configuration through a pull request | P6 (T6.08) |
| BR-F9-01 to BR-F9-07 and E-F9-01 to E-F9-05 ([F9](../../../02-functional/f09-team-collaboration/README.md)) | One person per ticket, approvals by the named people and recorded, the start rule across every person, shared configuration by pull request, personal credentials and settings, idle claims released | P6 |
| REQ-T03-07 ([T3](../../../03-technical/t03-git-host-adapters/README.md)) | The Git host adapters know the person behind each account | P6 (T6.08) |
| REQ-T04-07 ([T4](../../../03-technical/t04-project-management-adapters/README.md)) | The project-management adapters know the assignee of each item | P6 (T6.09) |
| BR-F6-07 ([F6](../../../02-functional/f06-board-gitflow-and-release/README.md)) | A card move updates the tickets that waited on it | P6 (T6.14) |
| UC-F7-10 ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) | The efficiency report of an epic | P6 (T6.15) |
| REQ-T03-06 ([T3](../../../03-technical/t03-git-host-adapters/README.md)) | The generated pipeline rebases every open pull request after a merge | P6 (T6.16) |
| D44 ([decision](../../../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)) | A verified assignee, never from `git config`, `hscaffold whoami --set` for plain Git | P6 (T6.08, T6.09) |

## <a id="epics"></a>🪜 Epics

| ID | Epic | Delivers | Where | Tickets | Parallel tasks for the agents |
| --- | --- | --- | --- | --- | --- |
| E6.1 | Board | The board created from the roadmap, moved as tickets progress, shown in the terminal | `src/hscaffold/module/board/`, `src/hscaffold/command/`, `tests/module/board/` | 5: T6.01 to T6.03, T6.14, T6.15 | Creation, state mapping and moves, terminal view, the update of the tickets that waited, the epic report |
| E6.2 | GitFlow and release | Publishing, branch verdicts, the release and the customer issue forms | `src/hscaffold/module/board/`, `src/hscaffold/extension/adapter/git/`, `tests/module/board/`, `docs/` | 5: T6.04 to T6.07, T6.16 | One agent per command, the release and rebase workflow templates per host beside their adapters |
| E6.3 | Working as a team | The people and their approval roles, the claim of a ticket, the start rule across every person's tickets, approvals by the people named for them, and everyone's work in progress ([D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md)) | `src/hscaffold/core/config/`, `src/hscaffold/module/board/`, `src/hscaffold/module/ticket/`, `src/hscaffold/extension/adapter/git/`, `src/hscaffold/extension/adapter/pm/`, `src/hscaffold/command/`, `tests/module/board/` | 5: T6.08 to T6.12 | The people model and its Git host matching; the claim per project-management adapter; the start rule across people; the approval record; the terminal view of work in progress |
| E6.4 | Commands from the chat | Every harness command a person runs, as a skill of each chosen AI coding tool ([D40](../../../06-decisions/product/d40-every-harness-command-is-a-skill.md)) | `src/hscaffold/extension/adapter/ai/`, `src/hscaffold/engine/managed/`, `tests/contract/` | 1: T6.13 | One agent per AI coding tool's skill templates, beside its adapter |

**Total: 4 epics, 16 tickets.**

## <a id="sprints"></a>🗓️ Sprint plan

A sprint groups tickets for reading, with no fixed length or dates. A ticket starts as soon as its own prerequisites (the ticket graph) are merged and the start rule allows it, as many at once as possible, under the team's cap ([D33](../../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md), [D48](../../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md)). Sprints
are numbered across the whole roadmap, so P6 holds S17 and S18.

| Sprint | Tickets | Sprint goal | What can be shown |
| --- | --- | --- | --- |
| [🗓️ S17](#s17) | T6.01 Board created from the roadmap · T6.02 Cards moved as tickets progress · T6.03 Board in the terminal · T6.04 Publish a branch with its automerge pull request · T6.08 People and their approval roles · T6.09 Claim a ticket · T6.15 The efficiency report of an epic | The board, the pull request and the claim | The board created on a sample tool, cards moving as a ticket runs, a branch published with its automerge pull request, two people named and a ticket claimed by one of them |
| [🗓️ S18](#s18) | T6.05 Branch verdicts and prune · T6.06 Release with its changelog and notes · T6.07 Customer issue forms and the approval label · T6.10 Start rule across every person's tickets · T6.11 Approvals by the people named for them · T6.12 Everyone's work in progress · T6.13 Every harness command a skill of each AI coding tool · T6.14 A card move updates the tickets that waited on it · T6.16 Open pull requests rebased after a merge | GitFlow, release and teamwork complete, every command run from the chat | The [demo](#demo) of this page |

**Total: 16 tickets** (S17 7, S18 9).

### <a id="s17"></a>S17: the board, the pull request and the claim

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T6.01 Board created from the roadmap | `hscaffold board create` reads the phases, epics and tickets of the roadmap's files and creates one board item per phase, epic and ticket through the project-management adapter, linked as parent and child, in the columns of `harness.yaml` ([UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/README.md), [BR-F6-05](../../../02-functional/f06-board-gitflow-and-release/README.md), [E-F6-01](../../../02-functional/f06-board-gitflow-and-release/README.md)). With no tool, it does nothing and says so ([REQ-T04-06](../../../03-technical/t04-project-management-adapters/README.md)) | `src/hscaffold/module/board/board/`, `src/hscaffold/command/board/create.py`, `tests/module/board/board/` | On a sample roadmap of 2 phases, 3 epics and 6 tickets and a stand-in tool per adapter, 11 items exist with their links. Running it again creates none twice. The "no tool" adapter creates nothing and exits zero. Tests pass on three systems |
| T6.02 Cards moved as tickets progress | The ticket states mapped to columns (Backlog, Ready, Planned, Running, In review, Done, as the project's `harness.yaml` names them) and the moves made by the ticket commands of P5 at each step ([UC-F6-02](../../../02-functional/f06-board-gitflow-and-release/README.md), [FL-F6-01](../../../02-functional/f06-board-gitflow-and-release/README.md), [BR-F6-06](../../../02-functional/f06-board-gitflow-and-release/README.md)). A move never changes a tracked file ([BR-F6-02](../../../02-functional/f06-board-gitflow-and-release/README.md)). A tool that is down delays the move and never stops a run | `src/hscaffold/module/board/column/`, `src/hscaffold/module/board/move/`, `src/hscaffold/module/ticket/run/`, `tests/module/board/column/`, `tests/module/board/move/` | Running a sample ticket moves its card through each column in order on every stand-in tool, and `git status` shows no file changed by the moves. With the tool unreachable, the run ends and the move is reported |
| T6.03 Board in the terminal | `hscaffold board` shows the board with the terminal kit ([UC-F6-03](../../../02-functional/f06-board-gitflow-and-release/README.md), [S-F6-01](../../../02-functional/f06-board-gitflow-and-release/README.md), [T9](../../../03-technical/t09-terminal-experience/README.md)): what is ready to start, planned, running, in review and done per phase, with each ticket's worktree and pull request. A plain form for CI and pipes | `src/hscaffold/module/board/view/`, `src/hscaffold/core/terminal/output/view/board/`, `src/hscaffold/command/board/show.py`, `tests/module/board/view/` | On the sample roadmap, the output lists each ticket under its column. The plain form holds no colour codes, and a snapshot test passes on three systems |
| T6.04 Publish a branch with its automerge pull request | The command `hscaffold board publish` (the layout lists no `publish` command) pushes a branch and opens its pull request with the automerge label through the Git host adapter ([UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/README.md), [BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/README.md)). It refuses the long-lived branches and any branch name outside GitFlow's prefixes (`feature/`, `bugfix/`, `release/`, `hotfix/`). Hooks of the generated harness refuse a direct push to them. The merge is done by the host's automerge once CI passes, never by an agent | `src/hscaffold/module/board/publication/`, `src/hscaffold/command/board/publish.py`, `tests/module/board/publication/` | On a stand-in host for each of GitHub, GitLab and Bitbucket, a feature branch is pushed and one pull request is opened with the automerge setting. Publishing from the main branch exits non-zero. On plain Git, only the push is done and the lack of the pull request is reported. Running it twice opens one pull request |
| T6.08 People and their approval roles | The people of the project and the roles that approve plans, code and releases, named in the shared configuration and matched to their Git host accounts through the adapter ([UC-F9-01](../../../02-functional/f09-team-collaboration/README.md), [UC-F9-02](../../../02-functional/f09-team-collaboration/README.md), [UC-F9-08](../../../02-functional/f09-team-collaboration/README.md), [E-F9-01](../../../02-functional/f09-team-collaboration/README.md), [E-F9-02](../../../02-functional/f09-team-collaboration/README.md), [E-F9-05](../../../02-functional/f09-team-collaboration/README.md), [BR-F9-05](../../../02-functional/f09-team-collaboration/README.md), [BR-F9-06](../../../02-functional/f09-team-collaboration/README.md), [REQ-T03-07](../../../03-technical/t03-git-host-adapters/README.md)). A newcomer installs, stores their own credentials and is ready with `hscaffold doctor` ([FL-F9-02](../../../02-functional/f09-team-collaboration/README.md)). The accounts are the verified ones of the host, never read from `git config`, and a project on plain Git is asked once with `hscaffold whoami --set`, as [D44](../../../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md) says ([REQ-T03-07](../../../03-technical/t03-git-host-adapters/README.md)). The key names of the configuration are set in the ticket | `src/hscaffold/core/config/people/`, `src/hscaffold/extension/adapter/git/github/account/`, `src/hscaffold/extension/adapter/git/gitlab/reader/`, `src/hscaffold/extension/adapter/git/bitbucket/reader/`, `src/hscaffold/extension/adapter/git/plain/account/`, `src/hscaffold/command/whoami.py`, `src/hscaffold/module/lifecycle/doctor/`, `tests/core/config/people/`, `tests/extension/adapter/git/account/` | On a sample project with two people, each matched to an account of a stand-in host, `hscaffold doctor` lists both with their roles. A person who names an unknown account or an unknown role is refused with the line. Credentials and personal settings are not in the shared configuration. On plain Git with no account, the person is asked once and `whoami --set` records the answer, and `git config` is never read for it. Tests pass on three systems |
| T6.09 Claim a ticket | A person claims a ticket and the claim is written on the board item through the project-management adapter, so that everyone sees it ([UC-F9-03](../../../02-functional/f09-team-collaboration/README.md), [UC-F9-06](../../../02-functional/f09-team-collaboration/README.md), [E-F9-03](../../../02-functional/f09-team-collaboration/README.md), [S-F9-02](../../../02-functional/f09-team-collaboration/README.md), [BR-F9-01](../../../02-functional/f09-team-collaboration/README.md), [BR-F9-07](../../../02-functional/f09-team-collaboration/README.md), [REQ-T04-07](../../../03-technical/t04-project-management-adapters/README.md)). A second claim on a claimed ticket is refused on the claim conflict screen. A ticket is handed over to another person, and a claim left idle is released after a set time, whose default is recorded as an assumption in the ticket. The assignee is a verified account and never one inferred from `git config`, and the adapters carry the assignee as a Must ([REQ-T04-07](../../../03-technical/t04-project-management-adapters/README.md), [D44](../../../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)) | `src/hscaffold/module/board/claim/`, `src/hscaffold/extension/adapter/pm/github/assignee/`, `src/hscaffold/extension/adapter/pm/jira/assignee/`, `src/hscaffold/extension/adapter/pm/gitlab/assignee/`, `src/hscaffold/command/claim.py`, `tests/module/board/claim/`, `tests/extension/adapter/pm/assignee/` | On a stand-in tool per adapter, one person claims a ticket and the item names them. A second person's claim exits non-zero and names the first. A hand-over changes the name. With the idle time passed, the claim is released. On a tool with no assignee, the lack is reported. A claim by an unverified account is refused |
| T6.15 The efficiency report of an epic | The efficiency report per epic, its levers fed to the next epic ([UC-F7-10](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md)). The report of a phase is unchanged | `src/hscaffold/module/rule/efficiency/`, `tests/module/rule/efficiency/` | On a recorded epic, the report is written from collected facts and a check that every figure comes from them passes. The report of a phase is the same bytes as before. Today's behaviour is unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)): the `default` pack reproduces today's flow and its existing tests pass unchanged. |

### <a id="s18"></a>S18: branches, release, customer issues and teamwork

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T6.05 Branch verdicts and prune | Every branch has one verdict: live, merged, abandoned or to keep ([UC-F6-05](../../../02-functional/f06-board-gitflow-and-release/README.md), [E-F6-02](../../../02-functional/f06-board-gitflow-and-release/README.md)). Only a live one is rebased onto the base branch. `prune` deletes the others after a backup bundle ([BR-F6-04](../../../02-functional/f06-board-gitflow-and-release/README.md)). The long-lived branches are never rewritten or deleted | `src/hscaffold/module/board/branch/`, `src/hscaffold/command/board/branches.py`, `tests/module/board/branch/` | On a sample repository with four kinds of branch, each gets its verdict. After `prune`, the backup bundle exists and restores a deleted branch. `develop` and the main branch survive a `prune --force` attempt. A repository with no `develop` and a shallow clone both work |
| T6.06 Release with its changelog and notes | `hscaffold release <version>` starts the release workflow of the host ([UC-F6-06](../../../02-functional/f06-board-gitflow-and-release/README.md), [FL-F6-02](../../../02-functional/f06-board-gitflow-and-release/README.md), [E-F6-03](../../../02-functional/f06-board-gitflow-and-release/README.md)): every suite runs, the changelog, the release notes and the test reports are written on `release/<version>`, and automerge merges, tags, publishes and brings it back to the development branch ([BR-F6-03](../../../02-functional/f06-board-gitflow-and-release/README.md)). The workflow file of each host is rendered from templates beside its adapter and managed like any generated file. The command asks the person before it starts ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/README.md)) | `src/hscaffold/module/board/release/`, `src/hscaffold/extension/adapter/git/github/templates/releases/`, `src/hscaffold/extension/adapter/git/gitlab/templates/releases/`, `src/hscaffold/extension/adapter/git/bitbucket/templates/releases/`, `src/hscaffold/command/release.py`, `tests/module/board/release/` | On a sample repository, the changelog groups the merged tickets since the last tag, and the notes and a test report file exist. Each host's rendered workflow passes its syntax check. A release with a failing suite stops before any tag. With no host, the command writes the files and says what it did not do |
| T6.07 Customer issue forms and the approval label | The issue forms of each host that a customer fills to report a bug or ask a feature ([UC-F6-07](../../../02-functional/f06-board-gitflow-and-release/README.md)), generated as managed files with the host adapter's issue form call ([T3](../../../03-technical/t03-git-host-adapters/README.md)). An issue an agent creates carries an approval label and stays in the first column until a maintainer removes it. No agent removes it ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/README.md)) | `src/hscaffold/module/board/issue/`, `src/hscaffold/extension/adapter/git/github/templates/issue_forms/`, `src/hscaffold/extension/adapter/git/gitlab/templates/issue_forms/`, `src/hscaffold/extension/adapter/git/bitbucket/templates/issue_forms/`, `tests/module/board/issue/` | Each host's form file is rendered and passes its schema. An issue created through the adapter by an agent carries the label, and a test shows the agent role's call to remove it refused. The form files are listed in the manifest |
| T6.10 Start rule across every person's tickets | The start rule reads the open tickets and pull requests of every person, through the adapters, from each person's own clone, and refuses a ticket that overlaps another person's ([UC-F9-04](../../../02-functional/f09-team-collaboration/README.md), [FL-F9-01](../../../02-functional/f09-team-collaboration/README.md), [BR-F9-04](../../../02-functional/f09-team-collaboration/README.md), [T6](../../../03-technical/t06-orchestrator/README.md)). The areas and files it compares are the ones the start rule of P5 already compares | `src/hscaffold/module/ticket/start/rule/`, `tests/module/ticket/start/rule/` | With two clones and a stand-in host, person A has a ticket open on a folder and person B's start on the same folder is refused and names A. A ticket on another folder starts. With the host unreachable, the start is refused with the reason, never allowed by guess |
| T6.11 Approvals by the people named for them | Every approval of a plan, of code and of a release is given only by a person who holds the role, and is recorded with their name and the time ([UC-F9-05](../../../02-functional/f09-team-collaboration/README.md), [E-F9-04](../../../02-functional/f09-team-collaboration/README.md), [BR-F9-02](../../../02-functional/f09-team-collaboration/README.md), [BR-F9-03](../../../02-functional/f09-team-collaboration/README.md)). The record is kept with the ticket's other files and the person is found through the account of the adapter | `src/hscaffold/module/ticket/approval/`, `src/hscaffold/module/ticket/plan/`, `src/hscaffold/module/ticket/push/approval/`, `src/hscaffold/module/board/release/`, `tests/module/ticket/approval/` | An approval by a person without the role is refused and the ticket does not move. An approval by the named person is written with their name and time. A release asks the person named for releases. Tests pass on three systems |
| T6.12 Everyone's work in progress | `hscaffold board` (or a view of it) shows who works on what: each person, their claimed tickets and their pull requests, in colour and in a plain form ([UC-F9-07](../../../02-functional/f09-team-collaboration/README.md), [S-F9-01](../../../02-functional/f09-team-collaboration/README.md), [T9](../../../03-technical/t09-terminal-experience/README.md)) | `src/hscaffold/module/board/work/in/progress/`, `src/hscaffold/core/terminal/output/view/work/in/progress/`, `tests/module/board/work/in/progress/` | On the sample project with two people, the output lists each person with their tickets. The plain form holds no colour codes, and a snapshot test passes on three systems |
| T6.13 Every harness command a skill of each AI coding tool | For every command of `hscaffold` that a person runs while working with the harness (the ticket, board, publish, branch and release commands of P5 and P6), a skill rendered in each AI coding tool chosen in `ai-tools`, at its scope, as a managed file, named after the command and its action in kebab-case (`tickets-approve <refs>`), that runs the command and shows its output in the chat, a confirmation asked in the chat ([REQ-T13-10](../../../03-technical/t13-ai-tool-settings-and-hooks/README.md), [D40](../../../06-decisions/product/d40-every-harness-command-is-a-skill.md)). A tool with no skills gets the form it offers, or the gap is reported ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/README.md)). The check of the AI tool folder names a person's command without its skill | `src/hscaffold/engine/managed/skill/`, `src/hscaffold/extension/adapter/ai/claude/templates/skills/`, `src/hscaffold/extension/adapter/ai/codex/templates/skills/`, `src/hscaffold/extension/adapter/ai/gemini/templates/skills/`, `src/hscaffold/extension/adapter/ai/cursor/templates/skills/`, `src/hscaffold/extension/adapter/ai/antigravity/templates/skills/`, `tests/contract/ai/skill/` | On a sample project with every tool chosen, each command of the catalogue has its skill in each tool's folder, listed in the manifest; a skill run with a stand-in `hscaffold` passes its arguments through; a command added to the catalogue without its skill fails the check and names it. Tests pass on three systems |
| T6.14 A card move updates the tickets that waited on it | Each card move also recomputes the tickets blocked by the moved one, paced under the tracker's write limits ([BR-F6-07](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md), [UC-F6-02](../../../02-functional/f06-board-gitflow-and-release/README.md)). The full sync stays for a missed move | `src/hscaffold/module/board/move/`, `tests/module/board/move/` | On a stand-in tool, moving a ticket to Done updates the cards that waited on it and no other, and a run of ten moves stays under the write limit set in the test. A missed move is repaired by the full sync. A move still never changes a tracked file. Today's behaviour is unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)): the `default` pack reproduces today's flow and its existing tests pass unchanged. |
| T6.16 Open pull requests rebased after a merge | The generated pipeline rebases every open pull request onto the main development branch after a merge, minding the CI minutes ([REQ-T03-06](../../../03-technical/t03-git-host-adapters/README.md)), as templates beside the GitHub and GitLab adapters (the host files for Bitbucket stay as they are) | `src/hscaffold/extension/adapter/git/github/templates/rebases/`, `src/hscaffold/extension/adapter/git/gitlab/templates/rebases/`, `tests/extension/adapter/git/rebase/` | A rendered workflow rebases two stand-in open pull requests after a merge and skips a pull request that is already up to date, and passes its host's syntax check. A conflict is reported on the pull request and nothing is forced. The pipeline files of T4.07 are unchanged. Today's behaviour is unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)): the `default` pack reproduces today's flow and its existing tests pass unchanged. |

## <a id="demo"></a>📽️ Demo

At the end of S18, a [team lead](../../../01-users/personas/u01-team-lead.md) shows, on a sample project on GitHub, then on
a second one on GitLab:

1. **The board.** `hscaffold board create` creates the items of the roadmap. `hscaffold board` shows them in the terminal.
2. **A ticket moves the cards.** `hscaffold ticket run T1.01` of [P5](06-p5-orchestrator-and-tickets.md): the card goes Planned, Running, In review. `git status` shows no file changed by it.
3. **A branch, published.** `hscaffold board publish` pushes a `feature/` branch and opens its pull request with automerge. CI passes and the host merges it.
4. **Branches.** `hscaffold board branches` lists each branch's verdict. `prune` deletes the merged ones after a backup bundle, and the bundle restores one.
5. **A release.** `hscaffold release 0.1.0` asks for confirmation, then the workflow runs every suite and writes the changelog and notes. The pull request merges, the tag exists and the development branch has the release back.
6. **A customer issue.** A customer files a bug with the form. The issue waits for the label to be removed by the maintainer.
7. **A team.** The team lead names a second person and their roles. The second person joins from their own clone with `hscaffold doctor`, claims a ticket, and `hscaffold board` shows who works on what. A claim on the same ticket is refused, and so is a start on the first person's folder. A plan approved by a person without the role is refused, and by the named person it is recorded with their name.
8. **A card that waited.** Moving a ticket to Done updates the cards of the tickets that waited on it, and a merge rebases the open pull requests.
9. **A second tool.** The same steps with Jira in place of GitHub Projects, and plain Git, which reports what it cannot do.

## <a id="exit"></a>🚪 Exit criteria

**Board**

- [x] The board is created from the roadmap's files on GitHub Projects, Jira and GitLab, with one item per phase, epic and ticket, and creating it twice makes no duplicate.
- [x] A ticket's card moves through its columns as the ticket progresses, and no moved card changes a tracked file.
- [x] `hscaffold board` shows the board in colour and in plain form.

**GitFlow**

- [x] A branch is published with its automerge pull request on GitHub, GitLab and Bitbucket, and on plain Git the lack is reported.
- [ ] A direct push to a long-lived branch is refused by the generated hooks and by the host's branch protection. _(not met: the generated hooks of T6.04 refuse it, but no engine step sets the host's branch protection and no test shows the host refusing the push)_
- [x] `prune` deletes only branches with a verdict that allows it, after a backup bundle, and never `develop` or the main branch.

**Release and issues**

- [ ] `hscaffold release <version>` ends with the changelog, the notes, the test reports, the tag and the merge, with no manual commit. _(not met: shown on a stand-in host only, and the flow has never made a tag or a merge, as no release was published, see D65)_
- [x] A release with a failing suite creates no tag.
- [x] The issue forms of each host are generated, and an agent's issue carries the approval label that only a maintainer removes.

**Team**

- [x] The people and their roles are named in the shared configuration and matched to their Git host accounts, and an unknown account or role is refused.
- [x] A ticket has one person at a time, the claim is on the board item, and a claim left idle is released (BR-F9-01, BR-F9-07).
- [x] The start rule refuses a ticket that overlaps another person's open ticket or pull request, read from each person's own clone (BR-F9-04).
- [x] An approval by a person without the role is refused, and each approval records its author and time (BR-F9-02, BR-F9-03).
- [x] The shared configuration changes only through a pull request, and credentials and personal settings stay out of it (BR-F9-05, BR-F9-06).
- [x] `hscaffold board` lists each person with their tickets, in colour and in plain form.
- [x] The person behind an account is verified and never read from `git config`, and plain Git asks once (D44).

**Updates and reports**

- [x] A card move updates only the cards of the tickets that waited on it, within the tracker's write limits, and open pull requests are rebased after a merge.
- [x] The efficiency report of an epic is written from collected facts, and the report of a phase is unchanged.
- [x] Today's behaviour is unchanged: the tests of T6.01 to T6.13 pass unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

**Quality**

- [ ] The convention tests, type check and tests pass on Windows, macOS and Linux. _(not met: no nightly CI run has passed on Windows since 2026-12-18: the tests failed there on 2026-12-19 and the type check has failed there since 2026-12-20)_
- [x] Each of BR-F6-01 to BR-F6-06 and BR-F9-01 to BR-F9-07 has a test that fails without its enforcement.

## <a id="dependencies"></a>⛓️ Dependencies

**Previous phases:** [P4](05-p4-git-hosts-project-management-and-credentials.md) (the Git host and project-management
adapters and the credential store) and [P5](06-p5-orchestrator-and-tickets.md) (the ticket states and the pull request
step). The templates of the workflow and form files use the managed files of [P1](02-p1-managed-files-and-ai-tools.md). Each ticket names its own prerequisites in the ticket graph ([D48](../../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md)): T6.08 and T6.09 need only P4, and [T5.23 of P5](06-p5-orchestrator-and-tickets.md) needs both, so nothing holds them until P5 is done.

**Decisions:** [D5](../../../06-decisions/product/d5-git-hosts-of-the-first-release.md), [D6](../../../06-decisions/product/d6-project-management-tools-of-the-first-release.md), [D9](../../../06-decisions/product/d9-modules-of-the-first-release.md), [D19](../../../06-decisions/technical/d19-os-keyring-and-environment-variables.md), [D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md) (several people work on one project), [D44](../../../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D48](../../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md).

**What P6 hands to the next phases**

| Phase | Takes from P6 |
| --- | --- |
| P8 QA persona fleet | The board and the issue forms, where the fleet's bugs are filed, and the people and roles the fleet's findings are assigned to |
| P9 Distribution, documentation and 1.0 | The release workflow that publishes every install channel and the 1.0 release |
| P10 SimpleERP on Harness-Scaffold | The board, GitFlow and release that replace SimpleERP's own scripts |

## <a id="risks"></a>🎲 Risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| Hosts and tools lack some features | Behaviour differs per host or tool | The contract suites of P4 and a lack always reported, with the "no tool" and plain Git paths tested |
| A release that fails halfway | A tag without a merge, or the reverse | Every suite runs before any tag, and the workflow does its steps in an order that a re-run can finish |
| Deleting a branch loses work | Unmerged work gone | A backup bundle first, the verdict decides, and the long-lived branches are never touched |
| Board and tickets drift | A card says Done for a ticket not merged | Done is defined once, by the ticket's merge, and the board only follows it |
| Customer forms invite abuse | Spam or secrets in issues | The approval label keeps new issues in the first column, and the forms warn against secrets |
| Two people start on the same files from two machines | The start rule of one clone misses the other's work | The rule reads open tickets and pull requests through the adapters, never a local state only ([BR-F9-04](../../../02-functional/f09-team-collaboration/README.md)), and a test with two clones proves it |
| A tool or a host has no assignee or account matching | A claim or an approval cannot name its person | The lack is reported, and the claim or the approval is refused rather than recorded without an author |
| An approval is given by the wrong person | A plan or a release goes ahead unreviewed | Roles are in the shared configuration, changed only through a pull request, and an approval records who gave it ([BR-F9-02](../../../02-functional/f09-team-collaboration/README.md), [BR-F9-05](../../../02-functional/f09-team-collaboration/README.md)) |
| A claim is never released | A ticket is stuck on a person who left | An idle claim is released after a set time ([BR-F9-07](../../../02-functional/f09-team-collaboration/README.md)), and a ticket can be handed over |

---

⬅️ [P5: Orchestrator and tickets](06-p5-orchestrator-and-tickets.md) · ⬆️ [Up](README.md) · ➡️ [P7: Project adoption](08-p7-project-adoption.md)
