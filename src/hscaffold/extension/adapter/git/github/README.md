<p align="center">
  <h1 align="center">🐙 <code>github/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="GitHub REST and GraphQL" src="https://img.shields.io/badge/GitHub-REST%20%2B%20GraphQL-181717?logo=github&logoColor=white">
  <img alt="Standard library HTTP" src="https://img.shields.io/badge/HTTP-standard%20library-555555">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The GitHub adapter</b> is the first <b>Git host adapter</b> of Harness-Scaffold. It implements the Git host
  interface on the GitHub API, public GitHub or an Enterprise Server, with the **token** of the credential store. It
  opens **pull requests** with their **automerge** label, reads the **check status** of each commit, sets **branch
  protection**, starts **workflows**, ships the **issue forms** of the harness and generates the **CI workflow** of a
  project. The **reserved operations** stay with a person.
</p>

> [!NOTE]
> **Status:** the adapter exists, built by ticket `T4.03` (this folder, with its contract suite in
> [`tests/contract/git/host/github/`](../../../../../../tests/contract/git/host/github/)). It is checked against a recorded
> GitHub API, not the live service. The GitLab and Bitbucket adapters, and the plain Git adapter with the hosting
> features off, come in later tickets of phase P4.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🛠️ The CI pipeline](#️-the-ci-pipeline)
- [🧾 Operations](#-operations)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🔧 Configuration](#-configuration)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The GitHub adapter is one of the Git hosts that the harness can work with. It sits in the adapter layer of the engine,
under [`adapter/git/`](../README.md), and it subclasses `GitHostAdapter` of [`host.py`](../host.py). The engine calls
it through that interface, and never through GitHub's API, so that a harness keeps the same workflow whatever the host
([REQ-T03-01](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)).

It is the host of the engine's own repository and of SimpleERP's harness, and the generalisation of what SimpleERP
does through `gh` ([D5](../../../../../../docs/specs/06-decisions/product/d5-git-hosts-of-the-first-release.md)).

The adapter delivers:

- [REQ-T03-02, the GitHub adapter](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md),
  which implements [I-T03-01, the Git host adapter interface](../../../../../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md);
- [REQ-T03-01, one interface for every Git host](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md),
  which it must satisfy in full;
- [REQ-T08-04, the actions reserved to a person](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md),
  for the four operations an agent is refused.

The scopes the token needs, and the way to give them, are in
[the GitHub adapter page](../../../../../../docs/technical/adapters/github.md)
([REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).
The adapter needs the `repo` and `workflow` scopes (`NEEDED_SCOPES`); `workflow` is required only to change a file of
`.github/workflows/`.

## 💼 Business logic

The adapter protects the company's work on GitHub, in business terms:

- **Work goes through a pull request, opened once.** A second `open_pull_request` for the same branch returns the pull
  request already open and opens no other, so a retried publication never duplicates the review
  ([UC-F6-04](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)).
- **A person decides what ships.** `merge_pull_request`, `set_branch_protection`, `start_workflow` and
  `create_release` are refused to an agent, with the operation and the adapter named. Only a person may call them
  ([REQ-T08-04](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
- **The main and development branches are never pushed or deleted** by the harness: `push_branch` and `delete_branch`
  refuse them for every caller.
- **Automerge is native when GitHub allows it.** `open_pull_request` puts the `automerge` label on every pull request it
  opens that is not a draft. `enable_automerge` turns native auto-merge on when the repository allows it, and otherwise
  keeps the label, so that the project's own workflow merges once the checks pass
  ([REQ-T03-06](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)).
- **A change to the CI files is never merged by a token that cannot.** When a pull request changes `.github/workflows/`
  and the token lacks the right to merge it, the adapter labels it `needs-person` and says why in a comment, so that a
  person takes it ([REQ-T03-02](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md)).
- **A check is judged by its latest run.** An older failed run of the same check does not block a pull request that a
  later run has passed.
- **A missing or refused token says how to fix it, and never shows its value.** The error names the credential and the
  command that sets it ([D19](../../../../../../docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md)).

- **The account is the token's, or the verified actor of a CI run.** `current_account` reads `GET /user` with the token, `HSCAFFOLD_GITHUB_TOKEN` first and then the keyring. In a GitHub Actions run (`GITHUB_ACTIONS` set), an automation account, or a token that cannot read its own account, is replaced by the actor of the run (`GITHUB_ACTOR`), when GitHub confirms that actor as a person ([REQ-T03-07](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md), [D44](../../../../../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).

## ⚙️ How it works

The engine awaits one operation of `GitHubAdapter`, a coroutine. The adapter awaits the calls of `GitHubClient`, which
sends the REST or GraphQL call with the token of the store, and `GitHubAnswer` turns GitHub's body into the models of
the engine. The diagram follows an `open_pull_request`, the most used operation, and every call in it is awaited.

```mermaid
sequenceDiagram
    autonumber
    participant Engine as Engine (ticket run)
    participant Adapter as GitHubAdapter
    participant Client as GitHubClient
    participant Answer as GitHubAnswer
    participant GitHub as GitHub API

    Engine->>Adapter: await open_pull_request(branch, base, title, body)
    Adapter->>Client: await GET the open pulls of the branch
    Client->>GitHub: request with the bearer token
    GitHub-->>Client: open pull requests
    Client-->>Adapter: body
    Adapter->>Answer: pull_request(body)
    alt a pull request is already open for the branch
        Answer-->>Adapter: PullRequest, returned as it is or with the label
    else none is open
        Adapter->>Client: await POST the new pull request
        Client->>GitHub: create it with the base and the title
        GitHub-->>Client: created pull request
        Client-->>Adapter: body
        Adapter->>Answer: pull_request(body)
        Answer-->>Adapter: PullRequest, then the automerge label is applied
    end
    Adapter-->>Engine: PullRequest, or a Degradation naming the operation
```

The mechanism, step by step, in the order it runs:

1. **The adapter is built from the configuration.** `GitHubAdapter.__init__` takes the `GitConfig`, the caller
   (`GitCaller`) and an optional store, and builds its client and its answer reader
   ([`github.py`](github.py)). A caller that is an agent is refused the reserved operations at the wrapper of each one.
2. **The client reads the token and picks the address.** [`client/client.py`](client/client.py) (`GitHubClient`) reads
   the token from the store, from `HSCAFFOLD_GITHUB_TOKEN` first and then the OS keyring. It uses `https://api.github.com`
   for public GitHub, and `/api/v3` and `/api/graphql` under `git.site` for an Enterprise Server. It opens only `http` and
   `https` addresses, through the [HTTP client](../../http/client.py) the adapters share, with a timeout of 30 seconds.
3. **Each call is sent once, then retried on a rate limit.** A rate limit is retried up to three times, waiting as long as
   GitHub asks and at most 60 seconds. A list is read page by page, following the `rel="next"` link.
4. **Errors keep the cause and hide the secret.** A refused or unreachable call raises a `SEGitHostError` of its family,
   naming the operation, and never quotes the token or the body.
5. **The answer is read into models.** [`reader/reader.py`](reader/reader.py) (`GitHubAnswer`) checks each body is the
   object or array it expects, reads the head commit, the approvals and the latest run of each check, and builds the
   `PullRequest`, `GitBranch`, `CheckRun` and `BranchProtection` models. A malformed body raises rather than guessing.
6. **Automerge and the label are applied.** `open_pull_request` creates the `automerge` label when it is missing, with
   the colour `0e8a16`, and puts it on the pull request. `enable_automerge` asks GitHub for native auto-merge through
   GraphQL when it can, and falls back to the label.
7. **A capability GitHub lacks degrades.** Each operation of a capability the host does not have returns a
   `Degradation` that names the operation, never a silent success.
8. **Reserved and long-lived operations are refused.** `merge_pull_request`, `set_branch_protection`, `start_workflow` and
   `create_release` are refused to an agent, and `push_branch` and `delete_branch` refuse the long-lived branches
   ([`host.py`](../host.py)).
9. **The issue forms ship with the adapter.** The two forms of the harness are in
   [`conf/templates/adapter/git/github/form/`](../../../../conf/templates/adapter/git/github/form): [`bug-report.yml`](../../../../conf/templates/adapter/git/github/form/bug-report.yml) and
   [`feature-request.yml`](../../../../conf/templates/adapter/git/github/form/feature-request.yml). They are copied to `.github/ISSUE_TEMPLATE/` of a
   repository, and each carries a warning never to paste a secret.
10. **The adapter is found by name.** [`pyproject.toml`](../../../../../../pyproject.toml) declares it in the
    `hscaffold.git_hosts` entry-point group as `github = "hscaffold.extension.adapter.git.github.github:GitHubAdapter"`. The
    registry lists it by its `git.host` value, and checks it against `GitHostAdapter.CONTRACT`.
11. **The adapter claims its remotes and names its CI files.** `GitHubAdapter` claims the remotes of `github.com`, and any
    sub-domain of it, through `claims_remote`, and lists the CI files of a project matching `.github/workflows/*.yml` and
    `.github/workflows/*.yaml` through `ci_files`, both inherited from `GitHostAdapter` of [`host.py`](../host.py)
    (`REMOTE_HOSTS` and `CI_PATHS`, in [`github.py`](github.py)). `hscaffold adopt` asks these questions of every adapter
    through the registry, to find the host of a project and its CI files
    ([I-T03-01, the Git host adapter interface](../../../../../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md);
    [UC-F2-01, scan an existing project](../../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)).

## 🧾 Operations

`GitHubAdapter` implements the 29 operations of [`GitHostAdapter.OPERATIONS`](../host.py). Six of them are public
wrappers in `host.py`, which check the caller or the branch and then call a private method of the adapter
(`_push_branch`, `_delete_branch`, `_merge_pull_request`, `_set_branch_protection`, `_start_workflow`,
`_create_release`). Every path below is under `/repos/<owner>/<name>`, written `{repo}`, taken from `git.repository`. A
missing `git.repository` raises `SEGitHostNotFoundError` before any call.

| Operation | What it does | Real call | Returns | Raises or degrades |
| --- | --- | --- | --- | --- |
| `describe` | Names the adapter and its capabilities, from the base class | none | `GitHostDescription` (`github`, interface `1`, capabilities sorted) | nothing |
| `check_access` | Reads the account behind the token and the scopes it holds | `GET /user`, scopes from the `X-OAuth-Scopes` header | `GitAccess` with `needed_scopes` `repo` and `workflow` | `SEGitHostUnauthorizedError` on a `401` or with no token |
| `current_account` | Reads the account behind the token | `GET /user` | `GitAccount`, kind `automation` for a `Bot`, else `person` | as above |
| `find_account` | Looks a handle up | `GET /users/{handle}` | `GitAccount`, or `None` on a `404` | other failures raise |
| `push_branch` | Pushes a branch from the working folder | `git push --set-upstream origin <branch>`, then `git rev-parse <branch>`, each limited to 120 s | `GitBranch` with the commit | `SEGitHostReservedError` on the main or development branch, whoever calls; `SEGitHostRefusedError` with the last line Git printed; `SEGitHostUnreachableError` when Git cannot run |
| `list_branches` | Lists the branches | `GET {repo}/branches`, paged | `List[GitBranch]` | a `Degradation` ("only the local branches are known") when GitHub is unreachable |
| `delete_branch` | Deletes a remote branch | `DELETE {repo}/git/refs/heads/<name>` | `None` | `SEGitHostReservedError` on a long-lived branch; a `Degradation` ("the branch is kept") when GitHub refuses |
| `find_pull_request` | Finds the open pull request of a branch | `GET {repo}/pulls?state=open&head=<owner>:<branch>` | `PullRequest` or `None` | nothing special |
| `open_pull_request` | Opens one pull request per branch, then labels it | `GET {repo}/pulls`, then `POST {repo}/pulls` with `head`, `base`, `title`, `body`, `draft` | `PullRequest`. An open one is returned as it is when it is a draft or already labelled, and labelled otherwise. A new draft is never labelled | the label step degrades by itself (see `label_pull_request`) |
| `get_pull_request` | Reads one pull request with its checks and approvals | `GET {repo}/pulls/{n}`, then `check_status` on its head commit, then `approvals` | `PullRequest` | `SEGitHostRefusedError` when the body has no head commit |
| `list_pull_requests` | Lists the pull requests of one state | `GET {repo}/pulls?state=open` or `closed`, paged | `List[PullRequest]` filtered to `open`, `closed` or `merged`, with no checks | nothing special |
| `ensure_label` | Creates a label when it is missing | `GET {repo}/labels/{name}`, then `POST {repo}/labels` on a `404` | `None` | nothing special |
| `label_pull_request` | Puts a label on a pull request | `POST {repo}/issues/{n}/labels`. For the automerge label, `GET {repo}/pulls/{n}/files` first | `None` | A `Degradation` when the pull request changes `.github/workflows/` and the token has no `workflow` scope: the pull request is labelled `needs-person`, a comment says why, and a person merges it |
| `enable_automerge` | Turns native auto-merge on | `GET {repo}`, `GET {repo}/pulls/{n}`, then the GraphQL mutation `enablePullRequestAutoMerge` with the method `MERGE`, else `SQUASH`, else `REBASE`, by what the repository allows | `None` | A `Degradation` when the repository has no auto-merge (the label is applied instead) or when GitHub refuses the mutation |
| `merge_pull_request` | Merges, then reads the pull request again | `PUT {repo}/pulls/{n}/merge`, then `get_pull_request` | `PullRequest` | `SEGitHostReservedError` to an agent |
| `check_status` | Merges the check runs and the commit statuses of a ref | `GET {repo}/commits/<sha>/check-runs` and `.../status`. A number is first resolved to its head commit | `List[CheckRun]` sorted by name: the latest run of each name, a newer status of the same name replacing a check run | `SEGitHostRefusedError` when a body lacks a field |
| `read_branch_protection` | Reads the rules of a branch | `GET {repo}/branches/<branch>/protection` | `BranchProtection` with the required contexts, the approving review count, force pushes and signed commits | An unprotected branch (`404`) gives a protection with the note "The branch is not protected."; a refusal degrades to "a person reads it in the repository settings" |
| `set_branch_protection` | Writes the rules of a branch | `PUT {repo}/branches/<branch>/protection` (strict checks, admins enforced), then `POST .../required_signatures` when signed commits are asked | `None` | `SEGitHostReservedError` to an agent |
| `approvals` | Lists the standing approvals | `GET {repo}/pulls/{n}/reviews`, paged | `List[Approval]`: the latest review of each reviewer, kept when it is `APPROVED`, oldest first | nothing special |
| `milestones` | Lists the open milestones | `GET {repo}/milestones?state=open`, paged | `List[str]` of titles | nothing special |
| `close_milestone` | Closes a milestone by its title | `GET {repo}/milestones?state=open`, then `PATCH {repo}/milestones/{number}` with `state` `closed` | `None` | `SEGitHostNotFoundError` when no open milestone has the title |
| `create_issue` | Creates an issue | `POST {repo}/issues` with `title`, `body`, `labels` | `GitIssue` (number and address) | nothing special |
| `issue_form_files` | Lists the two issue forms to copy | none | `PipelineFile` for `.github/ISSUE_TEMPLATE/bug-report.yml` and `feature-request.yml`, from [`conf/templates/adapter/git/github/form/`](../../../../conf/templates/adapter/git/github/form) | nothing |
| `pipeline_files` | Lists the CI workflow file | none | `PipelineFile` for `.github/workflows/ci.yml`, rendered from [`conf/templates/adapter/git/github/pipeline/`](../../../../conf/templates/adapter/git/github/pipeline) by `PipelineRender` | nothing |
| `start_workflow` | Dispatches a workflow, then finds its run | `POST {repo}/actions/workflows/{name}/dispatches`, then `GET .../runs?branch=<ref>&event=workflow_dispatch&per_page=1` | `WorkflowRun` | `SEGitHostReservedError` to an agent; a `Degradation` when no run is listed yet |
| `follow_run` | Reads a run again | `GET {repo}/actions/runs/{id}` | `WorkflowRun` | nothing special |
| `create_release` | Creates a release named after its tag, then uploads its files that are not attached yet | `POST {repo}/releases` with `tag_name`, `name`, `body` when the release is missing, then `POST` of each file to its `upload_url` on `uploads.github.com` | `None`, or the degradation of the files a person attaches | `SEGitHostReservedError` to an agent |
| `release_assets` | Lists the files attached to a release | `GET {repo}/releases/tags/<tag>`, then `GET {repo}/releases/<id>/assets`, paged | `List[str]`, sorted; none when the release does not exist | nothing special |
| `secret_exists` | Says whether a repository secret of a name exists, never its value | `GET {repo}/actions/secrets/<name>` | `bool` | nothing special |
| `review_comments` | Lists the review comments of a pull request, inline ones with their file and line, and its conversation comments | `GET {repo}/pulls/{n}/comments` and `GET {repo}/issues/{n}/comments`, paged | `List[ReviewComment]`, with the thread of each | nothing special; a host refusal is raised |
| `reply_to_comment` | Answers one review comment in its thread, and never resolves the thread. A conversation comment is answered with a new conversation comment | `POST {repo}/pulls/{n}/comments/{thread}/replies` for an inline comment, `POST {repo}/issues/{n}/comments` for a conversation one, with the text | `ReviewComment` of the answer, with the thread | `SEGitHostRefusedError` when GitHub refuses |
| `push_branch` with a lease | Pushes only when the remote branch is still at the commit the lease names | `git push --force-with-lease=refs/heads/<branch>:<lease>` after a check that the lease is an ancestor of the branch, through `_push_with_git` | `GitBranch` | `SEGitHostRefusedError` when the remote branch moved or the push would rewrite it |

The class has one public method of its own, `automerge_label`: it gives `git.automerge-label`, or `automerge` when it
is unset. The label colours are `0e8a16` for it and `d93f0b` for `needs-person`. The reserved-operation, long-lived-branch
and `degrade` helpers are the base class's, shared by every adapter.

`GitHubClient` adds `repository_path` (the `/repos/<owner>/<name>` prefix), `pages` (the paged read) and `graphql` (one
`POST` to the GraphQL address, which refuses an answer with `errors`). `GitHubAnswer` is the reader of
[`reader/reader.py`](reader/reader.py): `account`, `branch`, `pull_request`, `check_runs`, `approvals`, `protection`,
`workflow_run` and `issue` turn a GitHub body into a model, and the JSON body of a branch-protection write is built by the
private `_protection_body` of `GitHubAdapter`, and raise `SEGitHostRefusedError`
("The GitHub answer lacks `<key>`") when a field is missing or has the wrong type. A check run counts as `success` for
the conclusions `success`, `neutral` and `skipped`, as `pending` until it is `completed`, and as `failure` otherwise. A
commit status is `success` or `pending` or else `failure`.

### Release files

`create_release(tag, notes, assets)` creates the release, then uploads each file of `assets` that the release does not
hold yet, in the order given. A file already attached is never sent again, and a release is never replaced, so the call
can run again ([BR-F6-11](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)).
The bytes go to `uploads.github.com` only, the one upload host the client accepts, and never to an enterprise site's
upload address, which is refused before the token is sent. A file the host refuses does not stop the others: the
degradation names it, so that a person attaches it by hand. The full sequence is drawn in
[the GitHub adapter page](../../../../../../docs/technical/adapters/github.md#release-files).

### Credentials, limits, paging and retries

| Topic | What the code does |
| --- | --- |
| Credential | One bearer token, `Authorization: Bearer <token>`, read once per client from `HSCAFFOLD_GITHUB_TOKEN`, then from the keyring. None found raises `SEGitHostUnauthorizedError` with the command that sets it |
| Addresses | `https://api.github.com` and `https://api.github.com/graphql` for public GitHub. For another `git.site`: `<site>/api/v3` and `<site>/api/graphql`. Headers `Accept: application/vnd.github+json` and `X-GitHub-Api-Version: 2022-11-28` |
| Timeout | 30 seconds a request |
| Paging | `per_page=100`, following the `Link: rel="next"` header until none is left. A next link outside the API address raises `SEGitHostRefusedError`, and so does a body that is not a list |
| Rate limit | A `429`, or a `403` with `x-ratelimit-remaining: 0` or a `Retry-After`, is retried at most 3 times. The wait is `Retry-After` when sent, else the time to `x-ratelimit-reset`, else 1 second, and never more than 60 seconds. Still limited after 3 retries: `SEGitHostRateLimitedError` |
| Errors | `401` is `SEGitHostUnauthorizedError`, `404` is `SEGitHostNotFoundError`, `5xx` and a network failure are `SEGitHostUnreachableError` (not retried), any other status is `SEGitHostRefusedError` with GitHub's `message`. A GraphQL answer with `errors` is refused with the first message |

## 🛠️ The CI pipeline

The adapter generates one managed file, `.github/workflows/ci.yml`, from its templates, so that GitHub runs the checks of
every language pack of the project. It is the host's half of the merge rule: the checks of a pull request run here, and
the automerge label asks GitHub to merge it once they pass ([REQ-T03-06](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)).

When `init` or `upgrade` runs, the file is written with its hash in the manifest. A hand edit of it is drift, which
`hscaffold doctor --drift-only` reports, and a team that needs another step adds an override, which `upgrade` merges in
and keeps ([D15](../../../../../../docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md),
[UC-F3-02](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md)).

```mermaid
flowchart LR
    Config["harness.yaml: git.main-branch, git.development-branch, packs"] --> Render["PipelineRender"]
    Packs["Language packs: ci_steps"] --> Render
    Templates["conf/templates/adapter/git/github/pipeline/"] --> Render
    Render --> File[".github/workflows/ci.yml"]
    File --> Manifest["Manifest: path and hash"]
    Edit["Hand edit"] -. "drift, reported by doctor" .-> File
    Override["Override"] --> File
```

**When it runs.** The workflow is named `CI` and starts on two events:

- `pull_request`, for every pull request, whatever its base;
- `push` to the main branch and to the development branch, the two long-lived branches of `git.main-branch` and
  `git.development-branch` (`main` and `develop` by default).

The workflow token is read-only (`permissions: contents: read`), and the file holds no secret: a step needs none.

**One job per language pack.** Each pack that gives CI steps becomes one job, named after the pack, in the order of the
packs. When a pack has several folders, the second and later jobs take the pack's id with a `-2`, `-3`... suffix. Every
job starts with `ubuntu-latest` and checks the repository out with `actions/checkout@v4`. Then its steps follow, in
the order the pack gives them: for the Python pack, `install`, `lint`, `typecheck` and `test`; for the TypeScript pack,
the same commands of its toolchain. A step runs in its folder, in a subshell, when the pack is not at the root.

**How each tool is set up.** A job's tools are the versions its steps name, each set up once, before its steps:

| Tool | Set up by | Version source |
| --- | --- | --- |
| Python | `actions/setup-python@v5` | the pack's `python` version |
| uv | `astral-sh/setup-uv@v6` | the pack's `uv` version, as `<version>.x` |
| Poetry | `pipx install "poetry==<version>.*"` | the pack's `poetry` version |
| Node.js | `actions/setup-node@v4` | the pack's `node` version |
| pnpm | `pnpm/action-setup@v4` | the pack's `pnpm` version |

A tool with no template for this host is reported in the log and skipped. The job always runs on `ubuntu-latest`: this
host has no image template, so no tool chooses another image.

**What is not in it yet.**

- A job that runs only for what changed (REQ-T03-06, criterion 3, proposed).
- The automerge and the release jobs: the pipeline runs the checks, and the merge is left to the label and to the person.
- The syntax check of the rendered file against GitHub's schema, which the pipeline tests will run (REQ-T03-06, criterion 4).

## 🔁 Rebase after a merge

With `git.rebase-after-merge` true, the pipeline gets a `rebase` job, rendered from `conf/templates/adapter/git/github/pipeline/rebase.yml`
([REQ-T03-06](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), criterion 8).
It runs once per merge into the development branch, and not once per open pull request, so that the CI minutes stay low
([D42](../../../../../../docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md)).

- **The job.** It rebases each open pull request onto the development branch. A pull request that is already up to date
  is skipped, and a conflict is commented on the pull request, never forced
  ([BR-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)).
- **The token.** The job reads the secret `REBASE_TOKEN`, with `GITHUB_TOKEN` as the fallback.
- **Off by default.** With the key false or absent, nothing changes
  ([D47](../../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 🛡️ Branch protection reader

The `protection/` folder reads what GitHub enforces on a project that already has code. `GitHubProtectionReader` reads
the workflows of `.github/workflows/` (`*.yml` and `*.yaml`) as text, and never runs them. It walks each job and each
step, and keeps two kinds of entry: a `run` command, with the line where it starts and, for a multi-line value, the line
where it ends; and a `uses` call of a file of the project, a value that starts with `./`, with its line. A remote action
is skipped.

Before it reports a command, the reader masks the literal tokens it holds: a value that the workflow, the job or the
step sets in its `env` mapping is replaced by the name of its variable, so that no secret of the file reaches the
report ([REQ-T08-03](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
The environment is merged in that order: workflow, then job, then step.

The reader reads the ruleset of the host through the same interface as the other hosts, one operation of the Git host
interface ([REQ-T03-01](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)).
When GitHub refuses to show branch protection, the reader does not fail the adoption: it degrades the answer and names
the least-privilege token to give, a classic token with the scope `repo`, or a fine-grained token with the permissions
`Administration: read` and `Metadata: read`. A workflow that is not valid YAML, or not of the workflow shape, is refused
with the path and the line of the fault.

`hscaffold adopt` calls this reader to extract what the CI workflows, the hooks, the CODEOWNERS file and the branch
protection enforce ([UC-F2-04](../../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md)).

```mermaid
flowchart LR
    Adopt["hscaffold adopt"] --> Reader["GitHubProtectionReader"]
    Workflows[".github/workflows/*.yml"] --> Reader
    Reader --> Mask["mask: literal tokens become variable names"]
    Reader --> Jobs["PipelineJob: path, job, step, line, command"]
    Reader -. "branch protection refused" .-> Hint["Least-privilege token named"]
```

## 🕸️ Code graph

![graphify graph of src/hscaffold/extension/adapter/git/github](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out. Each node is a class, a method or a template key, coloured by its community. An edge is a call or an inheritance,
and a dashed edge is a link graphify inferred rather than read.

Its labelled nodes include `GitHubAdapter`, `GitHubAnswer` and `GitHubClient`. `GitHubAdapter` is
the bridge between the client and the answer reader, so a change to either one reaches the public operations. The graph is redrawn with:

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/github
```

## 📁 Structure

```text
github/
├── .graphify/
│   └── graph.svg                # The code graph of this folder
├── README.md                    # This page
├── __init__.py                  # The package, with no code of its own
├── github.py                    # GitHubAdapter: the Git host operations, the reserved ones and the automerge label
├── client/
│   ├── __init__.py              # The package, with no code of its own
│   └── client.py                # GitHubClient: the REST and GraphQL calls, the token, the retries and the errors
├── protection/
│   ├── __init__.py              # The package, with no code of its own
│   └── protection.py            # GitHubProtectionReader: the workflow commands and calls, masked and with their lines
└── reader/
    ├── __init__.py              # The package, with no code of its own
    └── reader.py                # GitHubAnswer: GitHub's bodies read into the engine's models
```

The two issue forms are not in this folder: they are in `src/hscaffold/conf/templates/adapter/git/github/form/`, the
templates the engine ships, with `bug-report.yml` (the bug report issue form) and `feature-request.yml` (the feature
request issue form), copied to `.github/ISSUE_TEMPLATE/`.

## 🔧 Configuration

The adapter is configured in the `git` section of `harness.yaml`, and its token is never written there:

| Key | Holds | Default |
| --- | --- | --- |
| `git.host` | The adapter's identifier, `github` | `github` |
| `git.site` | The address of the host, for an Enterprise Server. Public GitHub when it is not an Enterprise address | `https://github.com` |
| `git.repository` | The repository, as `owner/name` | none |
| `git.automerge-label` | The label `open_pull_request` and `label_pull_request` use for automerge | `automerge` |
| `git.main-branch`, `git.development-branch` | The long-lived branches that `push_branch` and `delete_branch` refuse | `main`, `develop` |

The token is read from `HSCAFFOLD_GITHUB_TOKEN`, or from the OS keyring under the `github` credential, set with
`hscaffold credentials set github`. The environment comes first. Its scopes are `repo` and `workflow`
([D19](../../../../../../docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md)).

## ✅ Testing

The adapter is tested by the Git host contract suite, run against a recorded GitHub API rather than the live service.
The suite is in [`tests/contract/git/host/github/`](../../../../../../tests/contract/git/host/github/): its replay server
answers each request from [`recording/contract.json`](../../../../../../tests/contract/git/host/github/recording/contract.json),
and `replay.unmatched` must stay empty, so an unrecorded call fails the test. The checks confirm that every request goes
under `/api/v3/` with the bearer token, and that the token is in no log record, no answer and no error
(`test_secret.py`).

```bash
uv run pytest tests/contract/git/host/github -n 2
```

## 📖 Related documentation

- [REQ-T03-02, the GitHub adapter](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md)
- [I-T03-01, the Git host adapter interface](../../../../../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [REQ-T08-04, the actions reserved to a person](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [D5, the Git hosts of the first release](../../../../../../docs/specs/06-decisions/product/d5-git-hosts-of-the-first-release.md)
- [D19, the OS keyring and the environment variables](../../../../../../docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md)
- [The Git host adapters](../README.md)
- [The contract suite](../../../../../../tests/contract/README.md)

<p align="center">
  <sub>Harness-Scaffold, the GitHub adapter. Licensed under Apache-2.0.</sub>
</p>
