# 🗂️ GitHub Projects adapter: least-privilege scopes

The GitHub Projects adapter is the project-management adapter of Harness-Scaffold for GitHub Projects. It implements the
project-management interface of
[I-T04-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
on the GitHub GraphQL API, as
[REQ-T04-02](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md)
states. Its code is in `src/hscaffold/extension/adapter/pm/github/`. This page lists the least-privilege token it needs, per
feature, as
[REQ-T08-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)
asks.

## Credential

The adapter reads the token `github` of the credential store, which holds it in the operating system keyring
([D19](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md)).

- Set it with `hscaffold credentials set github`.
- The environment variable `HSCAFFOLD_GITHUB_TOKEN` overrides the keyring when it is set.
- The token is never written to a configuration file or to a log, and never appears in an answer or an error.

## Scopes per feature

The adapter declares the scopes of each feature in `GitHubProjectAdapter.TOKEN_SCOPES`. The table lists one row per
feature.

| Feature | Scopes | Operations |
| --- | --- | --- |
| `board` | `project` | `ensure_project`, `columns`, `check_columns`, `create_item`, `list_items`, `move_item`, `board_url` |
| `issues` | `repo` | `create_item`, `read_item`, `update_item`, `link`, `move_item`, `close_item`, `assign`, `unassign`, `find_account`, `ensure_labels`, `remove_label`, `ensure_milestone`, `close_milestone`, `file_issue` |

For a public repository, `public_repo` may replace `repo` in the `issues` feature.

## What check_access reports

`check_access` compares the scopes granted to the token with the scopes needed. It reads the granted scopes from the
`X-OAuth-Scopes` header that GitHub returns for the authenticated user, and reports the account, the scopes granted and
the scopes needed.

- When GitHub gives scopes, the check lists the granted scopes against those needed, and nothing is guessed.
- A fine-grained token or an app gives no scopes. The check then says that the scopes were **not read**, and names the
  scopes to give the token. It does not assume that the token has them.

## What the project needs

The project's Status field holds the columns of `project-management.columns`, one option per column. `check_columns`
names each column that is missing from the Status field, with its state, so that the person can add it before a ticket
moves.

## Notes

- The assignee of an item is never changed by `update_item`, `move_item`, `close_item` or `link`.
- The token never appears in a return value, a log line or an error.
