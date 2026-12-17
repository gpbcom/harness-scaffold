# 🗂️ GitLab issues and boards adapter: least-privilege scopes

The GitLab issues and boards adapter is the project-management adapter of Harness-Scaffold for GitLab. It implements the
project-management interface of
[I-T04-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
on the GitLab REST API, as
[REQ-T04-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md)
states. Its code is in `src/hscaffold/extension/adapter/pm/gitlab/`. This page lists the least-privilege token it needs,
per feature, as
[REQ-T08-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)
asks.

## Configuration

The adapter reads the project-management settings of `harness.yaml`:

| Key | Value | Use |
| --- | --- | --- |
| `project-management.tool` | `gitlab` | Selects this adapter. |
| `project-management.site` | The address of the instance, such as `https://gitlab.com` | Where the calls go. |
| `project-management.project` | The project path, such as `group/name` | The project whose issues and board the calls act on. |
| `project-management.columns` | One GitLab state per ticket state | The columns of the board, as below. |

The REST calls go below the site, to its `/api/v4` path, and a project is named by its path, percent-encoded in the
address.

### Columns

The six ticket states map to GitLab's own states, as
[BR-F6-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)
gives them. The example of that rule, which the adapter's defaults follow:

| Ticket state | GitLab column |
| --- | --- |
| Backlog | Open, with no `status::` label |
| Ready | `status::ready` |
| Planned | `status::planned` |
| Running | `status::running` |
| In review | `status::in-review` |
| Done | Closed |

`check_columns` names each state whose list is missing from the board, so that the person can add it before a ticket
moves.

## Credential

The adapter reads the token `gitlab` of the credential store, which holds it in the operating system keyring
([D19](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md)).

- Set it with `hscaffold credentials set gitlab`.
- The environment variable `HSCAFFOLD_GITLAB_TOKEN` overrides the keyring when it is set.
- The same token serves the GitLab Git host adapter, so one token needs the scopes of both adapters (see
  [GitLab adapter](gitlab.md#one-token-for-both-adapters)).
- The token is never written to a configuration file or to a log, and never appears in an answer or an error.

## Scopes per feature

The adapter declares the scopes of each feature in `GitLabIssueAdapter.TOKEN_SCOPES`. The table lists one row per
feature.

| Feature | Scopes | Operations |
| --- | --- | --- |
| `board` | `api` | `ensure_project`, `columns`, `check_columns`, `list_items`, `move_item`, `close_item`, `board_url`, `ensure_labels` |
| `epics` | `api` | `link`, to put an issue in a group epic, or to create the epic of a roadmap item |
| `issues` | `api` | `create_item`, `read_item`, `update_item`, `list_items`, `file_issue`, `assign`, `unassign`, `find_account`, `remove_label`, `ensure_milestone`, `close_milestone` |

GitLab grants the scope `api` as a whole, so the three features need the same scope.

## How the board and the items map to GitLab

| Harness-Scaffold concept | GitLab object |
| --- | --- |
| Board | The issue board named `Roadmap` of the project, created once if it is missing |
| Board item | An issue of the project |
| Column of a state | A board list, which is the label of its `status::` state, or the Open and Closed states |
| Move | A change of the labels of the issue, and a close or a reopen for Done |
| Milestone | A project milestone, created when it is missing and closed on request |
| Assignee | The assignee of the issue, set by `assign` and removed by `unassign` |
| Labels | Project labels, created when they are missing |

`ensure_project` finds or creates one list per mapped column, so a run stopped half-way is completed by the next one.
`check_columns` and `move_item` report the lists a board lacks.

## How the links are made

| Harness-Scaffold link | GitLab link | Reported as |
| --- | --- | --- |
| Parent (phase, epic or ticket) | `epic`, in a group epic that GitLab has, the epic of the roadmap item being recognised by a marker line | Exact |
| Blocked by | `is_blocked_by` | Exact |
| Any other case, or GitLab refuses the epic or the link | `relates_to` | Not exact |

A link that is not exact is reported as such, so the person knows that GitLab holds only the closest relation.

## What check_access reports

`check_access` reads the account of the token and the scopes it holds, and compares them with the scopes needed. It
reports the account, the scopes granted and the scopes needed.

- When GitLab gives the scopes, the check lists the granted scopes against those needed, and nothing is guessed.
- When GitLab does not give the scopes, the check says that the scopes were **not read**, and names the scope to give
  the token. It does not assume that the token has them.

## Notes

- The assignee of an item and the labels a person set are kept: no write sends `assignee_ids`, and `assign` and
  `unassign` change the assignee only when asked.
- The token never appears in a return value, a log line or an error.
- The board the adapter works on is the one named `Roadmap`.
