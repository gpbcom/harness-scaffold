# 🐙 GitHub adapter

The GitHub adapter is the Git host adapter of Harness-Scaffold for GitHub, public or Enterprise Server. It implements the
Git host interface of [I-T03-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
on the GitHub REST and GraphQL APIs, as [REQ-T03-02](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md)
states. Its code is in `src/hscaffold/extension/adapter/git/github/`, and its least-privilege token scopes are listed below, as
[REQ-T08-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md) asks.

Its operations are coroutines: the engine awaits each one, and the adapter awaits its HTTP client, as
[the Git host interface](../interfaces/git-host.md) states.

## Configuration

| Key | Value | Use |
| --- | --- | --- |
| `git.host` | `github` | Selects this adapter. |
| `git.repository` | `owner/name` | The repository the calls act on. |
| `git.site` | Absent, or the address of a GitHub Enterprise Server | Where the calls go. |
| `git.automerge-label` | `automerge` by default | The label that asks for an automatic merge. |

When `git.site` is absent, or is `https://github.com`, the REST calls go to `https://api.github.com` and the GraphQL
calls to `https://api.github.com/graphql`. For an Enterprise Server, both go below the site: `<site>/api/v3` for REST
and `<site>/api/graphql` for GraphQL. The trailing slash of the site is ignored.

## Capabilities

The adapter declares every capability of the interface, `pipeline` included: its one file is the CI workflow below.

| Capability | Operations |
| --- | --- |
| `accounts` | `current_account`, `find_account`, `approvals` |
| `automerge` | `enable_automerge` |
| `branch-protection` | `read_branch_protection`, `set_branch_protection` |
| `check-status` | `check_status` |
| `issue-forms` | `issue_form_files`, `create_issue` |
| `labels` | `ensure_label`, `label_pull_request` |
| `pipeline` | `pipeline_files`, which gives `.github/workflows/ci.yml` |
| `pull-requests` | `find_pull_request`, `open_pull_request`, `get_pull_request`, `list_pull_requests` |
| `review-comments` | `review_comments`, `reply_to_comment` |
| `workflows` | `start_workflow`, `follow_run` |

Branch pushes and branch deletions go through Git and the REST references API. Milestones and releases are also
implemented, and the reserved operations are described in [Operations reserved to a person](#operations-reserved-to-a-person).

On GitHub Actions, `current_account` reads `GET /user` with the token. When the run is a CI run (`GITHUB_ACTIONS` is set) and the account is an automation, or the token cannot read its own account, the actor of the run (`GITHUB_ACTOR`) stands in, but only when GitHub confirms that actor as a person.

## CI pipeline

The adapter generates `.github/workflows/ci.yml` as a managed file, from `conf/templates/adapter/git/github/pipeline/`.
The workflow is named `CI` and starts on every pull request and on each push to `git.main-branch` and
`git.development-branch`. Each language pack that gives CI steps is one job, running on `ubuntu-latest`, which sets its
tools up (`actions/setup-python`, `astral-sh/setup-uv`, `pipx` for Poetry, `actions/setup-node` and `pnpm/action-setup`)
and then runs its steps. The workflow token is read-only, and the file holds no secret.

The file is managed: a hand edit is drift that `hscaffold doctor --drift-only` reports, and a team that needs another
step adds an override, which `upgrade` merges in ([D15](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md),
[REQ-T03-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)).

The release job is rendered from `templates/adapter/git/github/pipeline/release.yml`, and `ci.yml` gets the trigger that
starts it: a `workflow_dispatch` with the `version` input. The job runs `hscaffold release "$VERSION" --local` on the runner,
then opens a pull request from `release/<version>` to the main branch with the `automerge` label, waits for its merge, tags
the main branch, publishes the release and opens the pull request that brings the main branch back into the development
branch. It waits for every job of the pipeline, through `needs`. The person starts it with `hscaffold release`, which asks
for the confirmation, and never an agent ([REQ-T08-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

The rebase job is rendered from `templates/adapter/git/github/pipeline/rebase.yml` when `git.rebase-after-merge` is true,
which is false by default. The job runs once per push to the development branch, in its own concurrency group, and it
asks GitHub to rebase each open pull request onto that branch with `gh pr update-branch --rebase`. A pull request that is
already up to date is skipped. A pull request that conflicts, or that GitHub refuses to rebase, is commented on with a
request to rebase it by hand: the job never forces a branch. The token is `secrets.REBASE_TOKEN`, falling back to
`secrets.GITHUB_TOKEN`. A branch updated with `GITHUB_TOKEN` starts no new checks, so a project that needs the checks to
run again after a rebase sets `REBASE_TOKEN`
([REQ-T03-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md),
[D42](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md),
[BR-F6-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)).
Bitbucket and plain Git have no such job: their pipeline render reports the lack through `PipelineRender.rebase_lack`.

Not in the pipeline yet: a job that runs only for what changed, the automerge job, and the check of the file against
GitHub's schema.

## Credential

The adapter reads the token `github` of the credential store, which holds it in the operating system keyring
([D19](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md)).

- Set it with `hscaffold credentials set github`.
- The environment variable `HSCAFFOLD_GITHUB_TOKEN` overrides the keyring when it is set.
- The token is never written to a configuration file or to a log, and never appears in an answer or an error
  ([REQ-T08-03](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- A missing or refused token raises an unauthorised error that names the credential and the two ways to set it, and
  never the value.

## Pull request fields, comments and leases

The adapter reads three fields of a pull request beside its checks and approvals:

| Field | Read from | How it is read |
| --- | --- | --- |
| `head_commit` | `GET /repos/{repo}/pulls/{number}` | The `sha` of its `head`, so a lease can name the commit read. |
| `mergeable` | `GET /repos/{repo}/pulls/{number}` | The `mergeable` flag, or `None` while GitHub has not computed it. |
| `review_state` | `GET /repos/{repo}/pulls/{number}/reviews` | `CHANGES_REQUESTED` when a reviewer's latest review asks for changes, else `APPROVED` when one approves, else `NONE`. |

`review_comments(number, since)` returns a list of `ReviewComment` models, read from the inline comments with `GET /repos/{repo}/pulls/{number}/comments` and the
conversation comments with `GET /repos/{repo}/issues/{number}/comments`, both paged. When `since` is given, each request
carries it as a `since` query in UTC, and the comments are then kept by their posting or change time. They are sorted by
posting date, then by id.

`reply_to_comment(number, comment, body)` answers in the thread of the comment. An inline comment is answered with
`POST /repos/{repo}/pulls/{number}/comments/{thread}/replies`, where `thread` is the id of the comment the thread starts
from. A conversation comment has no thread on GitHub, so its answer is a new conversation comment, posted with
`POST /repos/{repo}/issues/{number}/comments`. The adapter never resolves a thread: it makes no call that resolves one.
The answer returns with the thread of the comment it answers.

`push_branch(branch, lease)` pushes through Git, as a branch push does, from the repository folder of the adapter. The
lease is checked first: the commit it names must be an ancestor of the branch, else nothing is pushed. The push then uses
`--force-with-lease` on that one reference, so a remote branch that has moved is refused and nothing is overwritten, and
a rewrite of its history is refused too. The refusal messages are those of
[the Git host interface](../interfaces/git-host.md#leases).

The scopes are unchanged: the comment calls need the `repo` scope that branches and pull requests already need, and the
lease push uses the credential that a branch push already uses.

## Least-privilege scopes

The adapter declares `NEEDED_SCOPES = ("repo", "workflow")` for a classic token. `check_access` compares them with the
`X-OAuth-Scopes` header that GitHub returns for the authenticated user, and `hscaffold doctor` reports the result.

| Classic scope | Needed for |
| --- | --- |
| `repo` | Branches, pull requests, labels, check status, branch protection, issues, releases and the merge of a pull request. |
| `workflow` | Changing a file under `.github/workflows/`, and starting a workflow. Without it, a pull request that changes the CI files is handed to a person. |

A fine-grained token reports no scopes, so `doctor` cannot read them: it reports them as `not read`, naming the scopes the engine needs, and the table below lists the permissions to give. The
matching fine-grained permissions of the repository are:

| Permission | Level | Needed for |
| --- | --- | --- |
| Contents | Read and write | Pushing and deleting branches, releases. |
| Pull requests | Read and write | Opening, reading and listing pull requests, merging, and reading their files and reviews. |
| Issues | Read and write | Labels on pull requests and issues, comments, and creating issues. |
| Metadata | Read | Reading the repository, which every call does. |
| Actions | Read and write | Starting a workflow and reading its runs. |
| Workflows | Write | Changing a file under `.github/workflows/`. |
| Commit statuses | Read | Reading the state of the checks of a commit. |
| Checks | Read | Reading the checks of a commit. |
| Administration | Read and write | Setting branch protection, including the signed commits of a branch. |

Read-only operations need only the read levels. Setting branch protection is the only call that needs Administration.

## Automerge

`enable_automerge` reads the repository settings first.

```mermaid
flowchart TD
    A[enable_automerge] --> B{allow_auto_merge on the repository?}
    B -- yes --> C[Pick the merge method: merge, then squash, then rebase]
    C --> D[GraphQL enablePullRequestAutoMerge]
    D -- accepted --> E[Native auto-merge is on]
    D -- refused --> F[Degradation: a person merges once the checks pass]
    B -- no --> G[Label the pull request with the automerge label]
    G --> H[The project's own workflow merges once the checks pass]
```

- With native auto-merge, GitHub merges the pull request itself once the checks pass.
- Without it, the adapter applies the label, and the project's own workflow merges the pull request once the checks pass.
- `open_pull_request` opens the pull request, or returns the open one of the branch, and always puts the automerge label on it.

## The needs-person path

A pull request that changes a file under `.github/workflows/` is labelled `needs-person` when its label is the automerge
label and the token has no `workflow` scope. The adapter creates that label (colour `d93f0b`), adds it, and posts a
comment that says the pull request changes CI files, that the token cannot merge them, and that a person reviews and
merges it. The call returns a degradation, and no automerge is applied
([REQ-T03-02](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md), criterion 5).

## Operations reserved to a person

The adapter lists four reserved operations, which an agent is refused: `merge_pull_request`, `set_branch_protection`,
`start_workflow` and `create_release`. The pushes of a branch and the deletion of a branch are long-lived operations
and are also reserved. The reserved calls are marked apart in the interface, and the engine refuses them when the caller
is an agent ([REQ-T08-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

The release reaches GitHub in two steps. `hscaffold release` on the person's machine checks the credential, the pushed
development branch and the person's answer, then starts the release workflow with `start_workflow` (reserved). The job of
the workflow publishes the release with `gh release create`, the GitHub counterpart of the reserved `create_release`, after
the merge of the release pull request.

## Release files

The engine attaches the files of a release itself: `create_release(tag, notes, assets)` of the interface creates the
release, then `_attach_assets` uploads each file that is not on the release yet
([I-T03-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)).
The release is read with `GET {repo}/releases/tags/<tag>`, and created by `POST {repo}/releases` when it is missing;
it is never replaced. The files already attached are listed with `GET {repo}/releases/<id>/assets`. Each missing file is
then sent as the raw body of a `POST` to the `upload_url` of the release, with its name in the query string and the
content type `application/octet-stream`. The upload goes to
`uploads.github.com`, the only public upload host the client accepts; on an enterprise site the token never goes there,
and the address is refused with `SEGitHostRefusedError` before any byte is sent
([BR-F6-11](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md),
[REQ-T02-07](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)).

```mermaid
sequenceDiagram
    participant Engine
    participant Release as GitHubRelease
    participant Client as GitHubClient
    participant GitHub as api.github.com
    participant Uploads as uploads.github.com
    Engine->>Release: create_release(tag, notes, assets)
    Release->>GitHub: GET /repos/{repo}/releases/tags/{tag}
    Release->>GitHub: POST /repos/{repo}/releases, when missing
    Release->>GitHub: GET /repos/{repo}/releases/{id}/assets
    loop each file not attached
        Release->>Client: upload(POST, upload_url?name=file)
        Client->>Uploads: bytes, with the token
    end
    Release-->>Engine: None, or a Degradation for the refused files
```

A file the host refuses does not stop the others: it is named in the degradation, which says to attach it by hand.

## Errors and rate limits

Every failure raises one of the Git host errors, built with the adapter's identifier, the operation that failed, a cause
and an action. The error names what went wrong and what to do next, and never the token.

| Error | Raised when |
| --- | --- |
| `SEGitHostUnauthorizedError` | The store has no token, or its keyring fails. |
| `SEGitHostNotFoundError` | GitHub answers `404`, or `git.repository` is not set. |
| `SEGitHostRefusedError` | GitHub refuses the call with another status, or its answer is not the expected object. |
| `SEGitHostUnreachableError` | The address cannot be reached, answers with a `5xx`, or is not an HTTP one. |
| `SEGitHostRateLimitedError` | The rate limit lasts through every retry. |

A rate limit is a `429`, or a `403` that reports no remaining quota or a `Retry-After` header. The client waits for the
`Retry-After` seconds, or until `X-RateLimit-Reset`, or one second when the host says nothing. It waits at most 60
seconds, and retries at most 3 times.

## Tests

The tests replay a recorded GitHub API. Its recording is `tests/contract/git/host/github/recording/contract.json`, which
holds each call's method, path, status, headers and body, with `{site}` standing for the configured address. The
recording gives the `X-OAuth-Scopes` of the token as `repo, workflow`. The adapter's own tests are in
`tests/extension/adapter/git/github/`, and the contract suite of the registry runs against this recording.
