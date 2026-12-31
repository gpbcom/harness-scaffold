<p align="center">
  <h1 align="center">🌿 <code>git/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Git hosts" src="https://img.shields.io/badge/hosts-GitHub%20%C2%B7%20GitLab%20%C2%B7%20Bitbucket%20%C2%B7%20plain%20Git-F05032?logo=git&logoColor=white">
  <img alt="Standard library HTTP" src="https://img.shields.io/badge/HTTP-standard%20library-555555">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The Git host adapters</b> give the engine <b>one set of 29 operations</b> over four hosts: pull requests, labels,
  automerge, checks, branch protection, workflows, releases and review comments. <b>An agent is refused four of them</b>, nobody may touch
  a <b>long-lived branch</b>, and what a host lacks comes back as a <b>degradation</b>, never as a silent success.
</p>

> [!NOTE]
> **Status:** the interface [`host.py`](host.py) and the four adapters are built: [GitHub](github/README.md),
> [GitLab](gitlab/README.md), [Bitbucket](bitbucket/README.md) and [plain Git](plain/README.md). Each is checked against a
> recorded API, never the live service. The pipeline file of each host is named by `pipeline_files`, rendered by
> `PipelineRender` from the template of the host, with no network call. The issue forms of GitLab and Bitbucket are still
> to come.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🔧 Configuration](#-configuration)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The folder holds the interface and one sub-folder per host. The engine and the modules call `GitHostAdapter` and never a
host's API, so a harness keeps the same workflow on whatever host a team uses
([REQ-T03-01](../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)).
It sits in [`adapter/`](../README.md), under [`extension/`](../../README.md), and uses only
[`core/`](../../../core/README.md) and [`model/`](../../../model/README.md): the Git calls of
[`core/git/`](../../../core/git/command/command.py), the credential store, and the models of
`model/extension/adapter/git/`.

| Folder or file | Holds | Specification |
| --- | --- | --- |
| [`host.py`](host.py) | `GitHostAdapter`: the interface, the guard and the logic every adapter shares | [I-T03-01](../../../../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) |
| [`github/`](github/README.md) | `GitHubAdapter`, public GitHub or an Enterprise Server, on REST and GraphQL | [REQ-T03-02](../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md) |
| [`gitlab/`](gitlab/README.md) | `GitLabAdapter`, gitlab.com or a self-managed instance, on REST API v4 | [REQ-T03-03](../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md) |
| [`bitbucket/`](bitbucket/README.md) | `BitbucketAdapter`, Bitbucket Cloud, on REST API 2.0 | [REQ-T03-04](../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md) |
| [`plain/`](plain/README.md) | `PlainGitAdapter`: no hosting feature, only the Git calls on the repository | [REQ-T03-05](../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md) |

Each adapter is registered in the `hscaffold.git_hosts` entry-point group of
[`pyproject.toml`](../../../../../pyproject.toml) as `github`, `gitlab`, `bitbucket` and `plain`, the values of
`git.host` in `harness.yaml`. Their HTTP clients subclass `GitHostClient` of [`http/git.py`](../http/git.py).

### The interface, class by class

`GitHostAdapter` is an abstract class. Its constructor takes the `GitConfig`, the caller (`GitCaller.AGENT` by default) and
a logger, and builds nothing else: an adapter makes no call and reads no credential until an operation runs.

| Member | What it does |
| --- | --- |
| `INTERFACE_VERSION`, `ID`, `CAPABILITIES`, `CONTRACT` | The version `"1"`, the `git.host` value an adapter sets, the `GitHostCapability` set it implements, and the `RegistryContract` (kind `git-host`, the 29 `OPERATIONS`) the registry checks it against |
| `OPERATIONS`, `CAPABILITY_OPERATIONS` | The 29 operations, and the operations each capability stands for (accounts, automerge, branch protection, check status, issue forms, labels, pipeline, pull requests, review comments, workflows) |
| `RESERVED_OPERATIONS` | `merge_pull_request`, `set_branch_protection`, `start_workflow`, `create_release` |
| `LONG_LIVED_OPERATIONS` | `push_branch`, `delete_branch` |
| `describe()` | Returns a `GitHostDescription`: the id, the interface version and the capabilities sorted by value |
| `reserved_operations()`, `agent_operations()` | The four reserved operations, and the 25 others in the order of `OPERATIONS` |
| `long_lived_branches()` | `git.main-branch` and `git.development-branch` of the configuration |
| `check_caller(operation)` | Raises `SEGitHostReservedError` when the operation is reserved and the caller is an agent |
| `check_branch(operation, branch)` | Raises `SEGitHostReservedError` when the branch, trimmed, is a long-lived one, for any caller |
| `degrade(operation, reason, instead, off)` | Logs at `WARNING` and returns a `Degradation` |
| `push_branch(branch, lease)`, `delete_branch` | Call `check_branch`, then the adapter's `_push_branch` or `_push_branch_with_lease` (when a lease is given), or `_delete_branch` |
| `review_comments`, `reply_to_comment` | Return a `Degradation` by default. An adapter that can read and answer comments overrides them, without a change to the interface version |
| `merge_pull_request`, `set_branch_protection`, `start_workflow`, `create_release` | Call `check_caller`, then the adapter's `_merge_pull_request`, `_set_branch_protection`, `_start_workflow` or `_create_release` |
| `_push_leased(folder, branch, lease)` | Checks that the lease is an ancestor of the branch (`git merge-base --is-ancestor`), then pushes with `--force-with-lease=refs/heads/<branch>:<lease>`, so the remote branch is never rewritten |
| `_push_with_git(folder, branch, lease)` | `git push --set-upstream origin <branch>`, then `git rev-parse <branch>`, through `GitCommandFactory` with a timeout of 120 seconds. A non-zero exit raises `SEGitHostRefusedError` quoting Git's last non-empty error line, and a Git that cannot start raises `SEGitHostUnreachableError` |
| The other operations | Abstract: each adapter writes them |

The guard sits in the base class, so no adapter can forget it: the public `push_branch` checks the branch before the
adapter's private `_push_branch` runs.

### The 29 operations on each host

`Q` is the host's own request, as the adapter's code sends it. A degradation names the operation and says what a person
does instead. Calls of an agent and of a person differ only for the four reserved operations, marked **R**.

| Operation | Capability | GitHub | GitLab | Bitbucket | Plain Git |
| --- | --- | --- | --- | --- | --- |
| `describe` | none | the base class | the base class | the base class | the base class |
| `check_access` | `accounts` | `GET /user`, scopes of the `x-oauth-scopes` header against `repo` and `workflow` | `GET /user`, then `GET /personal_access_tokens/self` for the scopes, against `api`. A degradation when GitLab gives no scopes | `GET /user`, through the reader | off |
| `current_account` | `accounts` | `GET /user` | `GET /user` | `GET /user` | off |
| `find_account` | `accounts` | `GET /users/<handle>` | `GET /users?username=<handle>` | `GET /users/<handle>` | off |
| `push_branch` | none | `git push` through the base class | `git push --set-upstream origin` through GitLab's own Git runner | a degradation: the API takes no push, run `git push` | `git push --set-upstream <remote> <ref>:<ref>`. A degradation when there is no remote |
| `list_branches` | none | `GET .../branches`, page by page | `GET .../repository/branches` | `GET .../refs/branches` | `git ls-remote --heads <remote>`, else `git for-each-ref` on the local branches when there is no remote or it is unreachable |
| `delete_branch` | none | `DELETE` the ref | `DELETE .../repository/branches/<name>`. Gone already is success. A host refusal is a degradation | `DELETE .../refs/branches/<name>` | `git push <remote> --delete refs/heads/<name>`. A degradation when there is no remote |
| `find_pull_request` | `pull-requests` | `GET .../pulls` filtered on the head | `GET .../merge_requests` | `GET .../pullrequests` | off, with the steps to merge by hand |
| `open_pull_request` | `pull-requests` | `GET` the open ones of the branch, `POST .../pulls` when none, then the `automerge` label | `POST .../merge_requests` | `POST .../pullrequests`. One already open is returned | off, with the steps to merge by hand |
| `get_pull_request` | `pull-requests` | `GET .../pulls/<n>` | `GET .../merge_requests/<n>` | `GET .../pullrequests/<n>` | off |
| `list_pull_requests` | `pull-requests` | `GET .../pulls?state=`, page by page | `GET .../merge_requests`, page by page | `GET .../pullrequests` in the state | off |
| `ensure_label` | `labels` | `GET` then `POST .../labels` | `GET` then `POST .../labels` | a degradation: no labels | off |
| `label_pull_request` | `labels` | `POST .../issues/<n>/labels`, or the hand-over to a person when the pull request changes `.github/workflows/` and the token lacks the scope | `PUT .../merge_requests/<n>` with `add_labels` | a degradation: no labels | off |
| `enable_automerge` | `automerge` | A GraphQL mutation when the repository has native auto-merge, else the label | `PUT .../merge` with `merge_when_pipeline_succeeds`. A refusal is a degradation | a degradation: no automerge through the API | off |
| `merge_pull_request` **R** | none | `PUT .../pulls/<n>/merge` | `PUT .../merge_requests/<n>/merge` | `POST .../pullrequests/<n>/merge` | off |
| `check_status` | `check-status` | `GET .../check-runs` and `GET .../status` of the ref or of the pull request's head. The latest run of each check counts | The jobs of the latest pipeline of a merge request, a commit or a branch. An empty list when there is no pipeline | `GET .../commit/<hash>/statuses`, the latest of each build | off |
| `read_branch_protection` | `branch-protection` | `GET .../branches/<b>/protection` | `GET .../protected_branches/<b>`, the project, `approval_rules` and `push_rule`. A degradation when the token may not read it | `GET .../branch-restrictions`. A degradation when the token may not read them | off |
| `set_branch_protection` **R** | `branch-protection` | `PUT` the protection, then `POST .../required_signatures` | `POST` or `PATCH .../protected_branches` | `POST` or `PUT .../branch-restrictions`. A degradation when signed commits are asked for | off |
| `approvals` | `accounts` | `GET .../pulls/<n>/reviews`, page by page | The notes of the merge request, read as approvals | The participants of the pull request whose `approved` is true | off |
| `milestones` | none | `GET .../milestones?state=open` | `GET .../milestones?state=active` | a degradation: no milestones | off |
| `close_milestone` | none | `PATCH` it with `state: closed` | `PUT` it with `state_event: close` | a degradation: no milestones | off |
| `create_issue` | `issue-forms` | `POST .../issues` | `POST .../issues` | a degradation | off |
| `issue_form_files` | `issue-forms` | The two YAML forms of `conf/templates/adapter/git/github/form/` (`bug-report.yml` and `feature-request.yml`), with their `config.yml` that turns blank issues off and links the security policy, to `.github/ISSUE_TEMPLATE/`, with no call | The Markdown templates `bug` and `feature` of `conf/templates/adapter/git/gitlab/issue/`, written to `.gitlab/issue_templates/` | a degradation | off |
| `pipeline_files` | `pipeline` | `.github/workflows/ci.yml`, from `conf/templates/adapter/git/github/pipeline/ci.yml`, rendered by `PipelineRender` | `.gitlab-ci.yml`, from `conf/templates/adapter/git/gitlab/pipeline/ci.yml`, rendered by `PipelineRender` | `bitbucket-pipelines.yml`, from `conf/templates/adapter/git/bitbucket/pipeline/ci.yml`, rendered by `PipelineRender` | off |
| `start_workflow` **R** | `workflows` | `POST .../dispatches`, then `GET .../runs` to find the run | `POST .../pipeline` with the ref and the variables | a degradation | off |
| `follow_run` | `workflows` | `GET .../actions/runs/<id>` | `GET .../pipelines/<id>` | a degradation | off |
| `create_release` **R** | none | `POST .../releases` | `POST .../releases` | a degradation: no releases | off |
| `review_comments` | `review-comments` | `GET {repo}/pulls/{n}/comments` and `GET {repo}/issues/{n}/comments`, paged | `GET {project}/merge_requests/{iid}/discussions`, paged, one comment per note | `GET .../pullrequests/{id}/comments`, paged | off |
| `reply_to_comment` | `review-comments` | `POST {repo}/pulls/{n}/comments/{thread}/replies` for an inline comment, `POST {repo}/issues/{n}/comments` for a conversation one | `POST {project}/merge_requests/{iid}/discussions/{thread}/notes` | `POST .../pullrequests/{id}/comments` with the comment as `parent` | off |

"Off" is a `Degradation` with `off=True` that says the hosting feature is off because the host is plain Git. It is logged at
`INFO` the first time a feature is met on an instance, and at `DEBUG` after. On plain Git `find_pull_request` and
`open_pull_request` carry the steps to merge by hand: `git switch <development>`, `git merge --no-ff <branch>`, `git push`.
The lease of `push_branch` (a push that only goes through when the remote branch is still at the commit the caller read) runs through
Git on plain Git, GitHub and GitLab, with `--force-with-lease`. Bitbucket has no push through its API, so its leased push degrades
like its plain one. An answer to a review comment is posted in the comment's thread, and no adapter resolves a thread.

The plain adapter adds three methods beyond the interface: `is_merged(branch, base)` (`git merge-base --is-ancestor`, local
ref first, then the remote's), `base_branch()` (the development branch when the repository has it, else the main branch)
and `merge_instructions(branch)`.

The capabilities each adapter declares are: GitHub and GitLab, every one; Bitbucket, `accounts`, `branch-protection`,
`check-status`, `pipeline`, `pull-requests` and `review-comments`; plain Git, none. The `review-comments` capability is
`GitHostCapability.REVIEW_COMMENTS`, the reading and the answering of a pull request's review comments.

## 📦 Releases, files and secrets

`create_release(tag, notes, assets)` creates a release and attaches its files, and it is reserved to a person. Each
host attaches them its own way, and an optional operation, `release_assets`, lists what is already attached, while
`secret_exists` reads whether a CI secret of a name exists, never its value. The package `release/` of each host holds
that code. The details of each host are in its own README and in
[the Git host interface page](../../../../../docs/technical/interfaces/git-host.md#releases-files-and-secrets).

| Host | Files of a release | Plain degradation when the host cannot |
| --- | --- | --- |
| [GitHub](github/README.md) | Uploaded to the release, through `uploads.github.com` | A `Degradation` names the files to attach by hand |
| [GitLab](gitlab/README.md) | Uploaded to the generic package registry and linked to the release | The refused files are named |
| [Bitbucket](bitbucket/README.md) | Uploaded to the Downloads of the repository, which has no releases | The refused files are named |
| [Plain Git](plain/README.md) | Off: no release and no file | `Degradation` with `off` set |

## 💼 Business logic

- **Work goes through a pull request, never a push to a long-lived branch.** `push_branch` and `delete_branch` refuse
  the main and the development branches for every caller
  ([BR-F6-01](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)).
- **A person decides what ships.** An agent is refused `merge_pull_request`, `set_branch_protection`, `start_workflow` and
  `create_release`, whatever the host
  ([REQ-T08-04](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
- **A lack is said, never hidden.** An operation the host cannot do returns a `Degradation` that names the operation, why,
  and what to do instead. It never raises for that, and it never claims success.
- **A pull request opens once.** A retried publication returns the pull request that is open and opens no second
  ([UC-F6-04](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)).
- **No secret leaves the clients.** The token, the headers and the addresses are in no log, no answer and no error
  ([REQ-T08-03](../../../../../docs/specs/03-technical/t08-credentials-and-safety/README.md)).
- **An agent never removes the approval label.** An issue an agent files carries the approval label, and only a person
  removes it. `ApprovalLabelGuard` refuses an agent the removal of that label with `SEGitHostReservedError` (operation
  `remove_approval_label`) and logs the refusal at `ERROR` ([REQ-T08-04](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md),
  [UC-F6-07](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md)).
- **Four hosts, one contract.** The same suite runs against each adapter
  ([REQ-T03-01](../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md),
  [D5](../../../../../docs/specs/06-decisions/product/d5-git-hosts-of-the-first-release.md)).

## ⚙️ How it works

```mermaid
sequenceDiagram
    autonumber
    participant Caller as Module or engine
    participant Look as AdapterLookup.git_host
    participant Base as GitHostAdapter (host.py)
    participant Ad as One adapter
    participant Cl as GitHostClient subclass
    participant Host as The host's API, or git

    Caller->>Look: git_host(config, caller)
    Look-->>Caller: the adapter named by git.host, built on config.git
    Caller->>Base: await merge_pull_request(7)
    Base->>Base: check_caller, an agent is refused here
    Base->>Ad: await _merge_pull_request(7)
    Ad->>Cl: await request(operation, method, path)
    Cl->>Cl: read the token once, send, retry a rate limit
    Cl->>Host: HTTPS with a bearer token
    Host-->>Cl: JSON, or an error status
    Cl-->>Ad: parsed JSON, or an SEGitHost error
    Ad-->>Caller: PullRequest, or a Degradation
```

Every operation that calls the host or Git is a coroutine. The engine awaits the operation, the adapter awaits its
client or its `GitCommand`, and nothing blocks while the network answers. The describing and guard methods stay
synchronous, since they call nothing.

1. **The adapter is found.** `AdapterLookup.git_host` reads `git.host`, asks the registry for the class of the
   `hscaffold.git_hosts` group, checks it is a `GitHostAdapter` subclass, and builds it with the Git configuration and the
   caller. A class that is not one raises `SERegistryContractError`.
2. **The guard runs first.** A reserved operation calls `check_caller`, and a branch operation calls `check_branch`,
   both in the base class and both logging at `ERROR` before they raise `SEGitHostReservedError`.
3. **The adapter does its part.** It awaits its host's requests through its client, reads the answers into the engine's
   models, and returns the model or a degradation. GitHub, GitLab and Bitbucket each split the code into the adapter, a
   `client/` and a `reader/`. Plain Git has a `repository/` that runs Git itself.
4. **The client carries the plumbing.** The `request`, `upload` and `user` calls of `GitHostClient` are coroutines, and
   `GitHostClient` sends `Authorization: Bearer <token>` and `User-Agent: hscaffold`,
   treats status 401 as a refused token, 404 as a missing resource, 5xx as an unreachable host and any other non-2xx as a
   refusal, and refuses a next page outside the API address, so the token is never sent elsewhere. The base
   [`HttpClient`](../http/client.py) reads the token at the first call, waits and retries on a rate limit (3 retries, 30
   seconds timeout, at most 60 seconds of wait), and maps each failure to the family of errors.
5. **Failures are errors of one family.** `SEGitHostUnauthorizedError`, `SEGitHostNotFoundError`,
   `SEGitHostRefusedError`, `SEGitHostRateLimitedError`, `SEGitHostUnreachableError` and `SEGitHostReservedError`, each with a
   cause and an action.
6. **Git runs through `GitCommand`.** The plain repository, and the lease push of every host, await `GitCommand` of
   `core/git/`, which starts `git` with asyncio, never through a shell.

## 🕸️ Code graph

![graphify graph of git](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder and its sub-folders,
its tests left out: each node is a module, a class, a function or a method, each colour a community of code that works
together, and a dashed edge a link graphify inferred rather than read. `GitHostAdapter` is the hub that joins the four
adapters. The graphs of the hosts are in their own READMEs.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git
```

## 📁 Structure

```text
git/
├── .graphify/       # The code graph of this folder, drawn by readmes.py
├── README.md        # This page
├── __init__.py      # Makes the package importable
├── host.py          # GitHostAdapter: the interface, the guard of reserved and long-lived operations, the Git push
├── label/           # ApprovalLabelGuard: the role guard that keeps the approval label for a person
├── bitbucket/       # BitbucketAdapter, with its BitbucketApi client and its BitbucketReader
├── github/          # GitHubAdapter, with its GitHubClient, its GitHubAnswer reader and the issue form templates
├── gitlab/          # GitLabAdapter, with its GitLabApi client and its GitLabReader
└── plain/           # PlainGitAdapter, with its PlainRepository
```

## 🔧 Configuration

The adapters read the `git` section of `harness.yaml`:

| Key | Holds |
| --- | --- |
| `git.host` | The adapter's id: `github`, `gitlab`, `bitbucket` or `plain` |
| `git.site` | The address of the host, for an Enterprise Server or a self-managed instance |
| `git.repository` | The repository, as `owner/name` or a project path |
| `git.main-branch`, `git.development-branch` | The two long-lived branches the guard protects |

The token is never in the file: it is read from `HSCAFFOLD_<NAME>_TOKEN` or the OS keyring, under the credential
`github`, `gitlab` or `bitbucket`, set with `hscaffold credentials set <name>`
([D19](../../../../../docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md)). Plain Git needs none.

## ✅ Testing

The contract suite runs the same checks on every host, against a recorded API, and a unit test folder mirrors each adapter.

```bash
uv run pytest tests/contract/git -n 2
uv run pytest tests/extension/adapter/git -n 2
```

## 📖 Related documentation

- [T3 Git host adapters](../../../../../docs/specs/03-technical/t03-git-host-adapters/README.md) and
  [I-T03-01, the Git host adapter interface](../../../../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md).
- [The adapters](../README.md), [the shared HTTP client](../http/client.py) and [the project-management adapters](../pm/README.md).
- [D5, the Git hosts of the first release](../../../../../docs/specs/06-decisions/product/d5-git-hosts-of-the-first-release.md).

<p align="center"><sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
