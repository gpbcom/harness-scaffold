<p align="center">
  <h1 align="center">🪣 <code>bitbucket/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Bitbucket Cloud REST 2.0" src="https://img.shields.io/badge/Bitbucket-REST%202.0-0052CC?logo=bitbucket&logoColor=white">
  <img alt="Standard library HTTP" src="https://img.shields.io/badge/HTTP-standard%20library-555555">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The Bitbucket adapter</b> is a <b>Git host adapter</b> of Harness-Scaffold for Bitbucket Cloud. It implements the
  Git host interface on the Bitbucket REST API 2.0, with the **token** of the credential store. It reads the
  **accounts**, the **branches**, the **pull requests** with their **build statuses** and the **branch restrictions**.
  What Bitbucket cannot do, such as **labels**, **milestones**, **releases** and **workflows**, is **degraded**: the
  adapter names the reason and the alternative, and makes no call.
</p>

> [!NOTE]
> **Status:** the adapter exists, built by ticket `T4.05` (this folder, with its contract suite in
> [`tests/contract/git/host/bitbucket/`](../../../../../../tests/contract/git/host/bitbucket/)). It is checked against a
> recorded Bitbucket API, not the live service. The pipeline file `bitbucket-pipelines.yml` is rendered by ticket
> `T4.07`, and the pipelines of projects with images, an API or front ends come with ticket `T4.17` of phase P4.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🧾 Operations](#-operations)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🔧 Configuration](#-configuration)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The Bitbucket adapter is one of the Git hosts that the harness can work with. It sits in the adapter layer of the
engine, under [`adapter/git/`](../README.md), and its class `BitbucketAdapter` subclasses `GitHostAdapter` of
[`host.py`](../host.py). The engine calls it through that interface and never through Bitbucket's API, so that a
harness keeps the same workflow whatever the host
([REQ-T03-01](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)).

The adapter delivers:

| Delivers | Specification |
| --- | --- |
| The Bitbucket adapter, which implements the Git host interface | [REQ-T03-04, the Bitbucket adapter](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md) |
| The interface it must satisfy in full | [I-T03-01, the Git host adapter interface](../../../../../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) |
| The Git hosts of the first release, Bitbucket among them | [D5, the Git hosts of the first release](../../../../../../docs/specs/06-decisions/product/d5-git-hosts-of-the-first-release.md) |
| What a host lacks is degraded and reported, never silently dropped | [REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) |
| The least-privilege scopes of the token, documented per adapter | [REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md) |

The adapter claims the remotes of its host, `bitbucket.org` and its sub-domains, through `claims_remote` of
[`host.py`](../host.py). When a project is scanned, `hscaffold adopt` asks the registry which adapter claims its
remote, and the adapter names its CI file, `bitbucket-pipelines.yml` at the root of the project, through `ci_files`
([I-T03-01](../../../../../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md),
[UC-F2-01, scan an existing project](../../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)).

## 💼 Business logic

- **The same workflow on Bitbucket.** A team that keeps its code on Bitbucket Cloud gets the harness's branches, pull
  requests, check status and branch restrictions, through the same interface as GitHub
  ([REQ-T03-04](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md)).
- **No silent loss.** Each operation Bitbucket cannot do returns a degradation, with the reason and what is done
  instead, so that the person reads the gap and the harness never pretends the step happened
  ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
- **A token that does only what the engine needs.** The adapter asks for the scopes of `NEEDED_SCOPES` and reports
  the scopes the token holds, so that a missing scope is seen at once
  ([REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).
- **Secrets stay secret.** The token is in no log record, no answer and no error, and it is never written to the
  configuration.

- **The account is the token's, or the verified actor of a CI run.** `current_account` reads `GET /user` with the token, `HSCAFFOLD_BITBUCKET_TOKEN`. In a Pipelines run (`BITBUCKET_BUILD_NUMBER` set), an automation account, or a token that cannot read its own account, is replaced by the triggerer of the step (`BITBUCKET_STEP_TRIGGERER_UUID`), looked up by the value it holds, when Bitbucket confirms it as a person ([REQ-T03-07](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md), [D44](../../../../../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).

## ⚙️ How it works

`BitbucketAdapter` composes one client and one reader. `BitbucketApi` makes the HTTP calls and maps their failures, and
`BitbucketReader` asks it for what an operation needs and reads the answers. Every operation that calls Bitbucket is a
coroutine: the engine awaits it, and the adapter awaits each request of `BitbucketApi`.

```mermaid
flowchart LR
    engine[Engine] --> adapter[BitbucketAdapter]
    adapter -->|await| api[BitbucketApi]
    adapter --> reader[BitbucketReader]
    reader -->|await| api
    api --> bitbucket[(Bitbucket Cloud API 2.0)]
    adapter -. degraded operation .-> degradation[Degradation, no call]
```

1. **The adapter is built.** `BitbucketAdapter` takes the Git configuration and builds one `BitbucketApi` for its
   repository and site, then one `BitbucketReader` on it, in [`bitbucket.py`](bitbucket.py).
2. **The token is read.** `BitbucketApi` takes the token from the environment variable `HSCAFFOLD_BITBUCKET_TOKEN`
   first, then from the keyring, in [`client/client.py`](client/client.py). Without one, the call stops with an unauthorised
   error that names the command to set it.
3. **The call is made.** `BitbucketApi` sends the request through the [HTTP client](../../http/client.py) the
   adapters share, only to `http` or `https`
   addresses, and retries a rate-limited call after the wait the host gives. Paged answers are read page by page.
4. **The failure is mapped.** A `401` or a `403` becomes `SEGitHostUnauthorizedError`, a `404` becomes
   `SEGitHostNotFoundError`, a `5xx` or an unreachable host becomes `SEGitHostUnreachableError`, a `429` that lasts
   through every try becomes `SEGitHostRateLimitedError`, and any other status or a non-JSON answer becomes
   `SEGitHostRefusedError`. All of them are members of the `SEGitHost*Error` family
   ([`model/git/exception/`](../../../../model/extension/adapter/git/exception/)).
5. **The reader answers.** [`BitbucketReader`](reader/reader.py) reads the account behind the token and checks its
   scopes against `NEEDED_SCOPES`. It lists and deletes branches, opens, reads, lists and merges pull requests, reads
   their approvals and the build statuses of a reference, and reads and writes the branch restrictions.
6. **A degradation is built.** For an operation Bitbucket cannot do, `_degraded` takes the reason and the alternative
   from `REASONS` and `INSTEAD` and returns a `Degradation` through `degrade`, with no network call, in
   [`bitbucket.py`](bitbucket.py).

### Operations Bitbucket cannot do

Each of these operations returns a degradation. The reason and the alternative are the adapter's `REASONS` and
`INSTEAD` entries, so the text the person reads is the text the code returns.

| Operation | Why Bitbucket cannot do it | Degradation: what is done instead |
| --- | --- | --- |
| `push_branch` | The API takes no push, with a lease or without one | Run `git push --set-upstream origin <branch>`. A push with a lease is not done by the adapter |
| `ensure_label` | Bitbucket pull requests have no labels | The pull request will not merge by itself |
| `label_pull_request` | Bitbucket pull requests have no labels | The pull request will not merge by itself |
| `enable_automerge` | No automerge of a pull request through the API | The pipeline of the project or a person merges once the checks pass |
| `milestones` | Bitbucket has no milestones | The project-management tool keeps them |
| `close_milestone` | Bitbucket has no milestones | The project-management tool keeps them |
| `create_issue` | Bitbucket reads no issue form | The issue goes to the project-management tool |
| `issue_form_files` | Bitbucket reads no issue form | The issue goes to the project-management tool |
| `start_workflow` | This adapter starts no pipeline | A person starts the pipeline in Bitbucket |
| `follow_run` | This adapter starts no pipeline | A person follows the pipeline in Bitbucket |
| `create_release` | Bitbucket has no releases | A person tags the release in Bitbucket |

Two more degrade without a failure of the call: `read_branch_protection`, when the token may not read the branch
restrictions (a person reads them in the repository settings), and `set_branch_protection`, when signed commits are
asked for, since Bitbucket Cloud has no signed-commit restriction (the other restrictions are set).

### Reading the protection of the pipeline

`BitbucketProtectionReader` reads the pipeline that Bitbucket runs, `bitbucket-pipelines.yml` at the root of the
project, so that `hscaffold adopt` can list the checks the project enforces
([UC-F2-04](../../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md)).
It is in [`protection/protection.py`](protection/protection.py), and `hscaffold adopt` calls it through the
`ProtectionReader` interface of the Git host adapters.

- **The file is read, never run.** The reader parses the YAML as text. It reads the `default` pipeline and the
  `branches`, `tags`, `bookmarks`, `pull-requests` and `custom` pipelines, through their steps and their `parallel`
  groups, in the order of the file.
- **One line per script item.** Each item of the `script` list of each step gives one `PipelineJob`, with the step
  name and the line where the item starts (a block scalar starts on the line after its `|` or `>`). Parallel steps are
  read like the others.
- **Literal tokens are masked.** Each script line passes through `mask` before it is returned, so that a token written
  in the file never reaches the report or a log
  ([REQ-T08-03](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- **Branch restrictions name their token.** Bitbucket's branch restrictions cannot be read without a token that has
  the scope `repository:admin`. When they cannot be read, the reader names that token, with the `TOKEN_HINT`
  `an access token with the scope repository:admin`, so that the person knows what to grant
  ([REQ-T03-01](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)).
- **A malformed file is refused.** A file that is not YAML, or whose shape is not a pipeline, raises
  `SEPipelineReadUnparsableError` and names the line.

### Release files

Bitbucket has no releases, so `BitbucketDownloads` in `release/release.py` puts the files of every release in the
Downloads of the repository. Each file whose name is not there yet is sent as the one `files` part of a multipart
`POST`, and a name already listed is never sent again, because Bitbucket would replace the file. A refused file is named
in the degradation. `secret_exists` reads the pipeline variable of the exact key
([BR-F6-11](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)).

## 🧾 Operations

`BitbucketAdapter` implements the 29 operations of [`GitHostAdapter.OPERATIONS`](../host.py). It declares six
capabilities (`ACCOUNTS`, `BRANCH_PROTECTION`, `CHECK_STATUS`, `PIPELINE`, `PULL_REQUESTS`, `REVIEW_COMMENTS`). A Bitbucket pull request has no label, so
`PullRequest.labels` is always empty. Every path below is under `/repositories/<workspace>/<slug>` (written `{repo}`),
taken from `git.repository`, and an address that is not `<workspace>/<slug>` raises `SEGitHostNotFoundError` before any
call. The answering work is in [`BitbucketReader`](reader/reader.py), which the adapter wraps.

The operations Bitbucket does, in the order of the interface:

| Operation | What it does | Real call | Returns | Raises or degrades |
| --- | --- | --- | --- | --- |
| `describe` | Names the adapter and its six capabilities | none | `GitHostDescription` | nothing |
| `check_access` | Reads the account behind the token and its scopes | `GET /user`, scopes from the `X-OAuth-Scopes` header | `GitAccess`, needed scopes `account`, `pullrequest:write`, `repository:admin`, `repository:write` | `SEGitHostUnauthorizedError` on a `401` or a `403`, or with no token |
| `current_account` | Reads the account behind the token | `GET /user` | `GitAccount` (login is the `nickname`, kind `person` for a `user`, else `automation`) | as above |
| `find_account` | Looks a user up | `GET /users/<handle>` | `GitAccount`, or `None` on a `404` | nothing special |
| `list_branches` | Lists the branches | `GET {repo}/refs/branches`, paged | `List[GitBranch]` with the commit hash of each target | nothing special |
| `delete_branch` | Deletes a remote branch | `DELETE {repo}/refs/branches/<name>` | `None` | `SEGitHostReservedError` on a long-lived branch |
| `find_pull_request` | Finds the open pull request of a branch | `GET {repo}/pullrequests?q=source.branch.name="<branch>" AND state="OPEN"` | `PullRequest` or `None` | nothing special |
| `open_pull_request` | Opens a pull request once per branch | `find_pull_request`, then `POST {repo}/pullrequests` with `title`, `description`, `source.branch.name`, `destination.branch.name`, `draft` | `PullRequest`, the open one when it exists | nothing special |
| `get_pull_request` | Reads one pull request, its approvals and its checks | `GET {repo}/pullrequests/{id}`, then `GET {repo}/pullrequests/{id}/statuses`, paged | `PullRequest`. The approvals are the participants whose `approved` is true | nothing special |
| `list_pull_requests` | Lists the pull requests of one state | `GET {repo}/pullrequests?state=OPEN`, `MERGED` or `DECLINED`, paged | `List[PullRequest]`. `DECLINED` and `SUPERSEDED` read as closed | nothing special |
| `merge_pull_request` | Merges a pull request | `POST {repo}/pullrequests/{id}/merge` | `PullRequest` from the answer | `SEGitHostReservedError` to an agent |
| `check_status` | Lists the build statuses of a ref | A branch name is resolved with `GET {repo}/refs/branches/<ref>`; then `GET {repo}/commit/<hash>/statuses`, paged | `List[CheckRun]` sorted by name, the most recent status of each `key`. `SUCCESSFUL` is success, `FAILED` and `STOPPED` are failure, and anything else is pending | nothing special |
| `read_branch_protection` | Reads the restrictions of a branch | `GET {repo}/branch-restrictions?pattern=<branch>`, paged | `BranchProtection`: the highest `require_approvals_to_merge` value, force push refused when a `force` restriction exists, every other kind listed in the notes | A `Degradation` ("a person reads the restrictions in the repository settings") when the token may not read them |
| `set_branch_protection` | Writes the restrictions of a branch | `GET {repo}/branch-restrictions?pattern=<branch>`, then `PUT .../<id>` when a restriction of that kind exists, else `POST`, with `branch_match_kind` `glob`. Kinds: `require_approvals_to_merge` when approvals are asked, `require_passing_builds_to_merge` (its value is the number of required checks) when checks are asked, and `force` when force push is refused | `None` | `SEGitHostReservedError` to an agent. A `Degradation` when signed commits are asked, after the other restrictions are written |
| `approvals` | Lists the approvals of a pull request | `GET {repo}/pullrequests/{id}` | `List[Approval]` from the participants who approved | nothing special |
| `review_comments` | Lists the comments of a pull request, with the root of each parent chain as its thread | `GET {repo}/pullrequests/{id}/comments`, paged | `List[ReviewComment]`; the thread is the root of the parent chain, or the comment itself | `SEGitHostRefusedError` when Bitbucket refuses |
| `reply_to_comment` | Answers one comment as a child of it, and never resolves the thread | `POST {repo}/pullrequests/{id}/comments` with the text and the comment as `parent` | `ReviewComment` of the answer | `SEGitHostRefusedError` when Bitbucket refuses |
| `pipeline_files` | Names the pipeline file the engine renders | none | `List[PipelineFile]` with `bitbucket-pipelines.yml` and its template `pipeline/ci.yml` | nothing special |

The 11 operations of the table "Operations Bitbucket cannot do", above, make no call and always return a `Degradation`:
`push_branch` (after the long-lived branch check, which still raises first), `ensure_label`, `label_pull_request`,
`enable_automerge`, `milestones`, `close_milestone`, `create_issue`, `issue_form_files`,
`start_workflow`, `follow_run` and `create_release`. `start_workflow` and `create_release` still refuse an agent first.

`BitbucketApi` adds `repository_path` (the `{repo}` prefix with a suffix) and `pages` (the paged read).
`BitbucketReader` has `me`, `look_up`, `access`, `branches`, `remove_branch`, `find_open_pull_request`,
`open_pull_request`, `read_pull_request`, `pull_requests_in_state`, `approvals_of`, `merge_pull_request`,
`checks_of_ref`, `checks_of_pull_request`, `read_protection` and `write_protection`, one for each call of the table.

### The pipeline file

`pipeline_files` names one managed file, `bitbucket-pipelines.yml` at the root of the repository. Its template is
`pipeline/ci.yml` in [`conf/templates/adapter/git/bitbucket/`](../../../../conf/templates/adapter/git/bitbucket/), and the
engine fills it through `PipelineRender` in
[`module/setup/generation/pipeline/render.py`](../../../../module/setup/generation/pipeline/render.py). The adapter itself
makes no call for it.

```mermaid
flowchart LR
    pr[Pull request] --> jobs[Jobs of ci.yml]
    push[Push to main or development] --> jobs
    jobs --> job1[Job of the first pack folder]
    job1 --> job2[Job of the next pack folder]
    job2 --> jobN[Last job]
```

- **When it runs.** The `pull-requests` section runs the jobs for every pull request (`**`). The `branches` section runs
  the same jobs for a push to the main branch and to the development branch, both read from `git` in `harness.yaml`.
  The jobs are written once, under a YAML anchor, and reused by both sections.
- **One step per language pack.** Each language pack with CI steps gives one job per folder it covers, named after the
  pack (a second folder of the same pack gets `-2`, `-3`...). A job holds one Bitbucket `step` with its name, its
  image and its script, and its steps run one after the other, in pack order, so that a failing step stops the job.
- **The script.** A step runs its arguments, shell-quoted, in a subshell that first changes to the pack's folder, unless
  the folder is the root.
- **The image.** The job uses the image of the first tool of its steps that has one: `python:<version>` for `python`,
  `node:<version>` for `node`. Without one it uses `buildpack-deps:bookworm`. Each tool of the job is installed before
  its steps, with `pip` for `uv` and `poetry`, and with `npm` for `pnpm`, at the version the pack gives.
- **Managed, not edited.** The file is a managed file of the engine, recorded with its hash
  ([REQ-T03-06](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md),
  [D15](../../../../../../docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md)). A hand edit is drift, and
  `hscaffold doctor --drift-only` flags it. To change the pipeline, a person writes an override, as D15 sets out, and does
  not edit the file.
- **No rebase job.** Bitbucket has no rebase job, so with `git.rebase-after-merge` true the pipeline does not rebase the
  open pull requests after a merge. `PipelineRender.rebase_lack` reports the lack
  ([REQ-T03-06](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), criterion 8).
- **What is not in it yet.** The jobs run on every change, not only on the paths that changed. The
  pipelines of projects with images, an API or front ends come with ticket `T4.17`.

### Credentials, limits, paging and retries

| Topic | What the code does |
| --- | --- |
| Credential | A bearer token, `Authorization: Bearer <token>`, from `HSCAFFOLD_BITBUCKET_TOKEN`, then the keyring. None found raises `SEGitHostUnauthorizedError` |
| Address | `https://api.bitbucket.org/2.0`, or `git.site` when it is set |
| Timeout | 30 seconds a request |
| Paging | Each page is an object with `values` and a `next` address, followed until `next` is missing. A `next` outside the API address raises `SEGitHostRefusedError` |
| Rate limit | A `429` is retried at most 2 times, waiting `Retry-After` or 1 second, never more than 60 seconds. Still limited: `SEGitHostRateLimitedError` |
| Errors | `401` and `403` are `SEGitHostUnauthorizedError`, `404` is `SEGitHostNotFoundError`, `5xx` and an unreachable host are `SEGitHostUnreachableError`, any other status is `SEGitHostRefusedError` with the `error.message` Bitbucket sends |

## 🕸️ Code graph

![graphify graph of bitbucket](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its labelled nodes include `BitbucketAdapter`,
`BitbucketReader` and `BitbucketApi`.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/bitbucket
```

## 📁 Structure

```text
src/hscaffold/extension/adapter/git/bitbucket/
├── README.md               # This page
├── __init__.py             # The package of the adapter
├── bitbucket.py            # BitbucketAdapter: the operations, degrades what Bitbucket cannot do
├── client/
│   └── client.py           # BitbucketApi: the HTTP client, the token and the error mapping
├── protection/
│   └── protection.py      # BitbucketProtectionReader: the script lines of bitbucket-pipelines.yml, masked
└── reader/
    └── reader.py           # BitbucketReader: accounts, branches, pull requests, statuses and restrictions
```

## 🔧 Configuration

The adapter reads the `git` section of the harness configuration: `git.host` set to `bitbucket`, `git.site`, and
`git.repository` as `<workspace>/<slug>`. The rows are in [`model/core/config/`](../../../../model/core/config/README.md).

The token is not in the configuration. It comes from one of two places, in this order:

1. the environment variable `HSCAFFOLD_BITBUCKET_TOKEN`;
2. the keyring, once it is set with `hscaffold credentials set bitbucket`.

The least-privilege scopes the token needs are the ones of `BitbucketReader.NEEDED_SCOPES`: `account`,
`pullrequest:write`, `repository:admin` and `repository:write`. The `account` scope reads the account behind the token,
`pullrequest:write` opens and merges pull requests, `repository:write` deletes branches, and `repository:admin` reads
and writes the branch restrictions. The adapter reports the scopes the
token holds next to the ones it needs, through `check_access`.

## 🚀 Usage

The engine builds the adapter from the `git.host` value `bitbucket`, through
`AdapterLookup` ([`lookup.py`](../../lookup/lookup.py)). To check the token and its scopes, a person runs the access check the
engine runs, which calls `BitbucketAdapter.check_access()`. Before that, store the token with
`hscaffold credentials set bitbucket`, or set `HSCAFFOLD_BITBUCKET_TOKEN`.

## ✅ Testing

The contract suite of the Git host adapters runs the Bitbucket adapter against its recording, a YAML replay of the
Bitbucket API served on `127.0.0.1` by a local stand-in server, so that no test reaches the live service. From the root
of the repository:

```bash
uv run pytest tests/contract/git/host/bitbucket -n 2
```

The suite runs on Windows, macOS and Linux, and its failure tests check that a broken answer is refused, through the
`SEGitHost*Error` family.

## 📖 Related documentation

- [REQ-T03-04, the Bitbucket adapter](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md)
- [I-T03-01, the Git host adapter interface](../../../../../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [REQ-T03-01, one interface for every Git host](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)
- [REQ-T05-07, what a tool lacks is degraded and reported](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [REQ-T08-05, least-privilege tokens documented per adapter](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)
- [D5, the Git hosts of the first release](../../../../../../docs/specs/06-decisions/product/d5-git-hosts-of-the-first-release.md)
- [The adapters of the Git hosts](../README.md)
- [The GitHub adapter, the first Git host](../github/README.md)
- [The contract suite](../../../../../../tests/contract/README.md)

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of SimpleERP's ticket harness · Apache-2.0</sub></p>
