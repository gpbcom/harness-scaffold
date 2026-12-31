<p align="center">
  <h1 align="center">🦊 <code>gitlab/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The GitLab adapter</b> is the <b>Git host adapter</b> of Harness-Scaffold for GitLab, on gitlab.com or on a
  self-managed instance. It turns the calls of the engine into <b>merge requests</b>, <b>pipeline jobs</b>,
  <b>protected branches</b> and <b>labels</b> of the GitLab REST API, and it answers with the same objects whatever the
  host. A feature that GitLab does not give comes back as a <b>degradation</b>, never as a guess, and the
  <b>token</b> is never written anywhere but the operating system keyring.
</p>

> [!NOTE]
> **Status:** the adapter exists and is covered by the Git host contract suite, run against a recorded GitLab API
> ([`tests/contract/git/host/gitlab/`](../../../../../../tests/contract/git/host/gitlab/)). It was built by the ticket that
> fills this folder (`T4.04`), as [REQ-T03-03](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md)
> asks. What comes next: the GitLab project-management adapter of
> [REQ-T04-04](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md),
> in the [roadmap](../../../../../../docs/specs/00-vision/roadmap/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🧩 The CI pipeline](#-the-ci-pipeline)
- [🧾 Operations](#-operations)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🔧 Configuration](#-configuration)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`gitlab/` is one of the Git host adapters of [`adapter/git/`](../README.md). The engine never calls GitLab itself: it
calls the **Git host interface**, [I-T03-01](../../../../../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md),
and the adapter named by `git.host: gitlab` answers it through the GitLab REST API v4. The adapter is selected by the
configuration of the project, `harness.yaml`, through `AdapterLookup` of [`adapter/lookup/`](../../lookup/lookup.py).

Who uses it: the people who run the harness on a GitLab project, through the tickets and the commands of the engine,
and the agents that open, label, merge and read merge requests on their behalf. The adapter serves the first release of
the Git hosts ([D5](../../../../../../docs/specs/06-decisions/product/d5-git-hosts-of-the-first-release.md)), next to GitHub
and Bitbucket.

**Remotes and CI file:** the adapter claims the remotes of its host, `gitlab.com`, and the sub-domains of it, when
`hscaffold adopt` looks for the Git host of an existing project ([UC-F2-01](../../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)).
It names its CI file, `.gitlab-ci.yml`, which `adopt` asks for through the registry of the adapters. A self-managed
GitLab site on another domain is not claimed by this adapter, so such a project is not matched to GitLab by its remote.

It delivers [REQ-T03-03](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md),
which implements [I-T03-01](../../../../../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md),
and the token rules of [D19](../../../../../../docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md).
Its least-privilege token scopes are listed in [the GitLab adapter page](../../../../../../docs/technical/adapters/gitlab.md),
as [REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md) asks.

## 💼 Business logic

- **One interface for every host.** A ticket is run the same way on GitLab as on GitHub. GitLab's merge request is the
  pull request, and merge when the pipeline succeeds is the automerge
  ([REQ-T03-03](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md)).
- **No guessing.** A feature GitLab does not give, or does not allow the token to use, returns a degradation that names
  the step a person takes instead. The table of [the GitLab page](../../../../../../docs/technical/adapters/gitlab.md#degradations)
  lists them, one per operation.
- **The token stays in the keyring.** The token is read from the credential store, `HSCAFFOLD_GITLAB_TOKEN` overriding
  it when set. It is sent only in the `PRIVATE-TOKEN` header, and never appears in a log, an answer or an error
  ([REQ-T08-03](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md),
  [D19](../../../../../../docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md)).
- **Least privilege, documented.** The adapter declares the scope it needs, `api`, and `hscaffold doctor` compares the
  scopes of the token with it. A missing scope is reported, and the token is never guessed
  ([REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).
- **Pushes go through Git, the rest through the API.** A branch is pushed with Git, and its merge request, labels,
  protection and deletion go through the REST API, so that the host's own rules apply.

- **The account is the token's, or the verified actor of a CI run.** `current_account` reads `GET /user` with the token, `HSCAFFOLD_GITLAB_TOKEN` first and then the keyring. In a GitLab CI run (`GITLAB_CI` set), an automation account (a `bot` user), or a token that cannot read its own account, is replaced by the actor of the run (`GITLAB_USER_LOGIN`), when GitLab confirms that actor as a person ([REQ-T03-07](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md), [D44](../../../../../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).

## ⚙️ How it works

The engine awaits each operation of `GitLabAdapter`, which awaits `GitLabApi` for every call. The diagram follows an
`open_pull_request`, and each call in it is awaited, so the engine never blocks on GitLab.

```mermaid
sequenceDiagram
    autonumber
    participant Engine as Engine command
    participant Adapter as GitLabAdapter
    participant Reader as GitLabReader
    participant Api as GitLabApi
    participant Store as Credential store
    participant GitLab as GitLab REST API v4

    Engine->>Adapter: await open_pull_request(branch, base, title, body)
    Adapter->>Adapter: await find_pull_request(branch)
    Adapter->>Api: await post("open_pull_request", /merge_requests)
    Api->>Store: read the token (first call only)
    Api->>GitLab: POST /projects/{path}/merge_requests, PRIVATE-TOKEN header
    alt 429 rate limit
        GitLab-->>Api: 429 and Retry-After
        Api->>GitLab: retry, at most RETRIES_MAX times
    end
    GitLab-->>Api: 201 merge request
    Api-->>Adapter: parsed JSON object
    Adapter->>Reader: to_pull_request(object, [], [])
    Reader-->>Adapter: PullRequest
    Adapter-->>Engine: PullRequest
```

The adapter, in the order an operation runs:

1. **The interface.** [`GitLabAdapter`](gitlab.py) subclasses `GitHostAdapter` of [`adapter/git/`](../host.py). It has
   one method per operation of the interface, and a `CAPABILITIES` set that is every capability, `PIPELINE` included.
2. **The client.** [`GitLabApi`](client/client.py) makes every call through the [HTTP client](../../http/client.py) the adapters share. It builds the address from
   `git.site` (`https://gitlab.com` by default) and `/api/v4`, percent-encodes the project path, and reads the token from
   the credential store at the first call. A paginated read goes through `get_all`, a page of `PAGE_SIZE_ITEMS` at a time.
   A rate limit is retried at most `RETRIES_MAX` times, and only addresses of `http` or `https` are opened.
3. **The reader.** [`GitLabReader`](reader/reader.py) turns GitLab's objects into the engine's models, and nothing else:
   merge requests and approvals, the jobs of a pipeline as checks, the protected branch with its approval and push
   rules, the account of the token and the accounts that are found.
4. **The operations.** Each operation checks its answer with `_object` or `_first`, and asks the client for the
   path it needs. `open_pull_request` opens the merge request, or returns the open one of the branch. `enable_automerge`
   sets `merge_when_pipeline_succeeds`. `check_status` reads the jobs of the latest pipeline of a ref. `read_branch_protection`
   and `set_branch_protection` read and write the protected branch.
5. **The degradations.** The tables of "Operations" below say which operation returns a `Degradation` and when.
   `issue_form_files` always degrades, and returns its Markdown templates as well. `check_access`, `delete_branch`,
   `enable_automerge`, `read_branch_protection` and `set_branch_protection` degrade when GitLab refuses or lacks
   something, and carry GitLab's own reason. `pipeline_files` never degrades: it gives the pipeline file, as
   described in [The CI pipeline](#-the-ci-pipeline). The class constant `DEGRADED_OPERATIONS` names the six operations
   that may degrade, for the documentation test of `tests/contract/git/host/gitlab/`; no branch of the code reads it.
6. **Errors.** A refused call raises an error of the Git host family
   (`SEGitHostRefusedError`, `SEGitHostUnauthorizedError`, `SEGitHostNotFoundError`), naming the operation and the
   action to take. The token is never in an error. The adapter logs the failure at `ERROR` before it raises the error, and logs the
   name of the error, never its value.

### The protection reader

[`GitLabProtectionReader`](protection/protection.py) is the part of the adapter that reads what GitLab enforces without
calling GitLab for the pipeline. It reads `.gitlab-ci.yml` as text, with the line of each `script` item of each job, and
never runs it ([UC-F2-04](../../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md)):

- **Jobs.** Each script line of each job is one command, in the file's order, with the line where it starts. Hidden
  jobs, whose key starts with a dot, and the global keywords (`default`, `include`, `stages`, `variables`, `workflow`,
  `image`, `services`, `cache`, `before_script`, `after_script`) are skipped.
- **Secrets.** A literal token in a command is masked with the name of its variable, so the command reads with
  `$TOKEN` and not with its value ([REQ-T08-03](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- **Branch protection.** When GitLab refuses the read of a branch's protection, the reader names the token to give it:
  a token with the scope `api` and the Maintainer role on the project.

`hscaffold adopt` calls the reader, through the registry of the readers of the Git host adapters, to extract the
commands of an existing project ([REQ-T03-01](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)).

## 🧩 The CI pipeline

The adapter owns one managed file, `.gitlab-ci.yml`, written at the root of the project as
[REQ-T03-06](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)
asks. The template is [`pipeline/ci.yml`](../../../../conf/templates/adapter/git/gitlab/pipeline/ci.yml), and
`pipeline_files` gives it without a call. `PipelineRender` fills the template with one job per language pack that
gives CI steps, and the engine records the file and its hash in the manifest.

- **When it runs:** on a merge request event, and on a push to the main branch or to the development branch of the
  project. Every job sits in the single stage `checks`.
- **The jobs:** one per pack, with the pack's id as its name (`python`, `typescript`), and a suffix for each further
  folder of the pack. A job's image is `python` or `node` at the version of the pack's tool, or
  `buildpack-deps:bookworm` when no tool has an image. The job sets up `uv`, `poetry` or `pnpm` with `pip` or `npm`,
  then runs the steps of the pack in order.
- **Managed:** a hand edit of `.gitlab-ci.yml` is drift, flagged by `hscaffold doctor --drift-only`. The change is an
  override in the configuration and the overrides folder, merged in at each render
  ([D15](../../../../../../docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md)).
- **Not in it yet:** the run only for what changed, the release job,
  and the safeguards of projects with images, an API or front ends. The page
  [GitLab adapter](../../../../../../docs/technical/adapters/gitlab.md#ci-pipeline) lists them.

## 🔁 Rebase after a merge

With `git.rebase-after-merge` true, the pipeline gets a `rebase` job, rendered from `conf/templates/adapter/git/gitlab/pipeline/rebase.yml`
([REQ-T03-06](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), criterion 8).
It runs once per merge into the development branch, and not once per open merge request, so that the CI minutes stay low
([D42](../../../../../../docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md)).

- **The job.** It rebases each open merge request onto the development branch. A merge request that is already up to date
  is skipped, and a conflict is commented on the merge request, never forced
  ([BR-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)).
- **The token.** The job reads the secret `REBASE_TOKEN`.
- **Off by default.** With the key false or absent, nothing changes
  ([D47](../../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

### Release files

`GitLabRelease` in `release/release.py` creates the release, then sends each file that has no asset link yet to the
generic package registry (`PUT`), and links it to the release as a `package` asset. A linked file is never sent again,
and a file GitLab refuses is named in the degradation while the others go on. The upload uses the HTTP client of the
REST API only, so no other host receives the token. `secret_exists` reads the CI/CD variable of the exact name, and
never its value ([BR-F6-11](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md),
[REQ-T02-07](../../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)).

## 🧾 Operations

`GitLabAdapter` implements the 29 operations of [`GitHostAdapter.OPERATIONS`](../host.py) on GitLab's REST API v4. GitLab
calls a pull request a merge request, and the adapter maps the one to the other: `PullRequest.number` is the `iid` of the
merge request. Every path is under `/projects/<url-encoded group/project>` (written `{project}`), taken from
`git.repository`. A missing `git.repository` raises `SEGitHostRefusedError` before any call. Six operations are public
wrappers of `host.py` that check the caller or the branch before the private method runs.

| Operation | What it does | Real call | Returns | Raises or degrades |
| --- | --- | --- | --- | --- |
| `describe` | Names the adapter and its capabilities (every capability, `PIPELINE` included) | none | `GitHostDescription` | nothing |
| `check_access` | Reads the account and the scopes of the token | `GET /user`, then `GET /personal_access_tokens/self` | `GitAccess`, needed scope `api` | A `Degradation` ("give the token the scope api") when GitLab gives no scopes (`404`); `SEGitHostUnauthorizedError` on a `401` |
| `current_account` | Reads the account behind the token | `GET /user` | `GitAccount` (`username`, `name`, `bot` makes it `automation`) | as above |
| `find_account` | Looks a username up | `GET /users?username=<handle>` | `GitAccount`, or `None` when the list is empty | nothing special |
| `push_branch` | Pushes a branch from the current folder | `git push --set-upstream origin <branch>`, then `git rev-parse <branch>`, through `GitProcess` | `GitBranch` | `SEGitHostReservedError` on a long-lived branch; `SEGitHostRefusedError` with Git's cause |
| `list_branches` | Lists the branches | `GET {project}/repository/branches`, paged | `List[GitBranch]` | nothing special |
| `delete_branch` | Deletes a remote branch | `DELETE {project}/repository/branches/<name>` | `None`, also when the branch is already gone (`404`) | `SEGitHostReservedError` on a long-lived branch; a `Degradation` ("delete it on GitLab by hand") when GitLab refuses |
| `find_pull_request` | Finds the open merge request of a branch | `GET {project}/merge_requests?source_branch=<branch>&state=opened` | `PullRequest` or `None` | nothing special |
| `open_pull_request` | Opens a merge request once per branch | `find_pull_request`, then `POST {project}/merge_requests` with `source_branch`, `target_branch`, `title`, `description` | `PullRequest`. A draft takes the title prefix `Draft: `. If the open one exists it is returned. If GitLab refuses the post, the branch is looked up once more, in case another call won the race, before the error is raised | `SEGitHostRefusedError` |
| `get_pull_request` | Reads one merge request with its jobs and approvals | `GET {project}/merge_requests/{iid}`, then the jobs of its `head_pipeline`, then the notes | `PullRequest` | nothing special |
| `list_pull_requests` | Lists the merge requests of one state | `GET {project}/merge_requests?state=opened`, `merged` or `closed`, paged | `List[PullRequest]`, with no checks or approvals | nothing special |
| `ensure_label` | Creates a label when it is missing | `GET {project}/labels/<name>`, then `POST {project}/labels` on a `404`, the colour with a leading `#` | `None` | nothing special |
| `label_pull_request` | Adds a label | `PUT {project}/merge_requests/{iid}` with `add_labels` | `None` | nothing special |
| `enable_automerge` | Merges when the pipeline succeeds | `PUT {project}/merge_requests/{iid}/merge` with `merge_when_pipeline_succeeds` true | `None` | A `Degradation` ("merge it by hand once its pipeline succeeds") when GitLab refuses |
| `merge_pull_request` | Merges now | `PUT {project}/merge_requests/{iid}/merge` | `PullRequest` read from the answer, with no checks | `SEGitHostReservedError` to an agent |
| `check_status` | Lists the jobs of the latest pipeline of a ref | A number: `GET {project}/merge_requests/{n}/pipelines`. A 40-digit hex ref: `GET {project}/pipelines?sha=<sha>`. Any other ref: `GET {project}/pipelines?ref=<ref>`. Newest first. Then `GET {project}/pipelines/{id}/jobs` | `List[CheckRun]` sorted by name, one per job name (the highest job id wins). `success` is `success`, `failure` is `failed` or `canceled`, anything else is `pending`. An empty list when no pipeline exists | nothing special |
| `read_branch_protection` | Reads the protection of a branch | `GET {project}/protected_branches/<branch>`, `GET {project}`, `GET {project}/approval_rules`, `GET {project}/push_rule` | `BranchProtection`. Force push comes from `allow_force_push` (allowed when the branch is not protected). Approvals are the highest `approvals_required` of the rules that apply to the branch. Signed commits are `reject_unsigned_commits`. `required_checks` is always empty, and a note says whether the whole pipeline must succeed | A `Degradation` ("read it in the project's settings") when GitLab refuses or the token is refused. A rule or push rule that is not available is noted, not an error |
| `set_branch_protection` | Writes the protected branch | `GET {project}/protected_branches/<branch>`, then `POST {project}/protected_branches` or `PATCH` it, with `allow_force_push` | `None` when only force push was asked | `SEGitHostReservedError` to an agent. A `Degradation` that lists the rules GitLab does not set here: required checks, required approvals and signed commits. The force-push rule is still written |
| `approvals` | Lists the standing approvals | `GET {project}/merge_requests/{iid}/notes`, ascending by creation, paged | `List[Approval]` from the system notes "approved this merge request" and "unapproved this merge request": the last note of each author counts | nothing special |
| `milestones` | Lists the active milestones | `GET {project}/milestones?state=active`, paged | `List[str]` of titles | nothing special |
| `close_milestone` | Closes a milestone by its title | `GET {project}/milestones?title=<name>`, then `PUT {project}/milestones/{id}` with `state_event` `close` | `None` | `SEGitHostNotFoundError` when no milestone has the title |
| `create_issue` | Creates an issue | `POST {project}/issues` with `title`, `description`, `labels` joined by commas | `GitIssue` from `iid` and `web_url` | nothing special |
| `issue_form_files` | Lists the issue templates to copy | none | `PipelineFile` for `.gitlab/issue_templates/bug.md` and `feature.md`, from [`conf/templates/adapter/git/gitlab/issue/`](../../../../conf/templates/adapter/git/gitlab/issue) | nothing |
| `pipeline_files` | Gives the CI file | none | `PipelineFile` for `.gitlab-ci.yml`, from [`conf/templates/adapter/git/gitlab/pipeline/`](../../../../conf/templates/adapter/git/gitlab/pipeline/ci.yml), filled by `PipelineRender` | nothing |
| `start_workflow` | Starts a pipeline | `POST {project}/pipeline` with `ref` and the inputs as `variables`, sorted by key | `WorkflowRun` | `SEGitHostReservedError` to an agent |
| `follow_run` | Reads a pipeline again | `GET {project}/pipelines/{id}` | `WorkflowRun` | nothing special |
| `create_release` | Creates a release | `POST {project}/releases` with `tag_name` and `description` | `None` | `SEGitHostReservedError` to an agent |
| `review_comments` | Lists the review comments of a merge request, with their thread | `GET {project}/merge_requests/{iid}/discussions`, paged, one `ReviewComment` per note | `List[ReviewComment]`, the thread being the discussion id | nothing special; a host refusal is raised |
| `reply_to_comment` | Answers one comment in its discussion, and never resolves the discussion | `POST {project}/merge_requests/{iid}/discussions/{thread}/notes` with the text | `ReviewComment` of the answer | `SEGitHostRefusedError` when GitLab refuses |
| `push_branch` with a lease | Pushes only when the remote branch is still at the commit the lease names | `git push --force-with-lease=refs/heads/<branch>:<lease>` through `_push_with_git` in the folder the process was started in, after the ancestor check of the base class | `GitBranch` | `SEGitHostRefusedError` when the remote branch moved or the push would rewrite it |

Two things differ from the GitHub adapter. The adapter takes no folder argument: its plain `push_branch` calls Git itself in the folder the process was started in (`Path.cwd()`), with the remote `origin`, then reads the commit with `rev-parse`; only its lease push goes through the shared `_push_with_git`, also in `Path.cwd()`. And `GitLabAdapter` takes no credential store: its `GitLabApi` is built with the default `CredentialStore`.

The adapter's own public method `degradations` lists the two standing ones (`issue_form_files` and
`read_branch_protection`). `GitLabApi` adds `project_path`, the verbs `get`, `post`, `put`, `patch` and `delete`, and
`get_all`, the paged read. `GitLabReader` has `to_account`, `to_check_state`, `to_checks`, `to_run`, `to_state`,
`state_query`, `to_pull_request` (a `locked` merge request reads as closed, and a merge request is a draft when `draft`
or `work_in_progress` is true), `to_approvals` and `to_protection`.

### Credentials, limits, paging and retries

| Topic | What the code does |
| --- | --- |
| Credential | A personal access token in the header `PRIVATE-TOKEN`, from `HSCAFFOLD_GITLAB_TOKEN`, then the keyring. None found raises `SEGitHostUnauthorizedError` |
| Address | `git.site`, or `https://gitlab.com`, plus `/api/v4`. Only `http` and `https` addresses are opened |
| Timeout | 30 seconds a request |
| Paging | `per_page=100&page=N`, until the header `X-Next-Page` is empty |
| Rate limit | A `429` is retried at most 3 times, waiting `Retry-After` or 1 second, never more than 60 seconds, then `SEGitHostRateLimitedError`. There is no other retry |
| Errors | A `401` is `SEGitHostUnauthorizedError`. A `403` with `insufficient_scope` is the same, naming the missing scope. `404` is `SEGitHostNotFoundError`, `5xx` and an unreachable host are `SEGitHostUnreachableError`, any other status is `SEGitHostRefusedError` with GitLab's `message` or `error` |

## 🕸️ Code graph

![graphify graph of gitlab](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its labelled nodes include `GitLabAdapter`, `GitLabApi` and `GitLabReader`.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/gitlab
```

## 📁 Structure

```text
gitlab/
├── .graphify/             # The code graph and its report
├── README.md              # This page
├── __init__.py            # The package, with no code of its own
├── gitlab.py              # GitLabAdapter: the Git host interface on the GitLab REST API
├── client/
│   ├── __init__.py        # The package, with no code of its own
│   └── client.py          # GitLabApi: the REST calls, the token, the retries and the pages
├── protection/
│   ├── __init__.py        # The package, with no code of its own
│   └── protection.py      # GitLabProtectionReader: the script lines of .gitlab-ci.yml, read as text
└── reader/
    ├── __init__.py        # The package, with no code of its own
    └── reader.py          # GitLabReader: merge requests, approvals, checks, accounts and protected branches
```

The two issue templates are not in this folder: they are in `src/hscaffold/conf/templates/adapter/git/gitlab/issue/`,
the templates the engine ships, with `bug.md` (the bug report template) and `feature.md` (the feature request template),
copied to `.gitlab/issue_templates/`.

## 🔧 Configuration

| Key | Value | Use |
| --- | --- | --- |
| `git.host` | `gitlab` | Selects this adapter |
| `git.site` | The address of the instance, such as `https://gitlab.com` | Where the calls go |
| `git.repository` | The project path, such as `group/name` | The project the calls act on |
| `git.automerge-label` | The label of the GitHub adapter | Not read by the GitLab adapter, which asks for merge when the pipeline succeeds |

The token is the credential `gitlab`, set with `hscaffold credentials set gitlab`, or the environment variable
`HSCAFFOLD_GITLAB_TOKEN` when it is set. Its scopes are listed in [the GitLab adapter page](../../../../../../docs/technical/adapters/gitlab.md#token-scopes).

## ✅ Testing

The adapter is tested against a recorded GitLab API, with no network: the contract suite of
[`tests/contract/git/host/gitlab/`](../../../../../../tests/contract/git/host/gitlab/) starts a stand-in server that replays
its cassette, and runs the Git host checks on `GitLabAdapter`.

```bash
uv run pytest tests/contract/git/host/gitlab -n 2
```

## 📖 Related documentation

- [GitLab adapter](../../../../../../docs/technical/adapters/gitlab.md): the operations, the configuration, the token scopes
  and the degradations, for the people who run the adapter.
- [t03-git-host-adapters](../../../../../../docs/specs/03-technical/t03-git-host-adapters/README.md): the requirements and
  the interface of the Git host adapters, including [REQ-T03-03](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md).
- [D5](../../../../../../docs/specs/06-decisions/product/d5-git-hosts-of-the-first-release.md): the Git hosts of the first release.
- [Roadmap](../../../../../../docs/specs/00-vision/roadmap/README.md): the ticket that builds this adapter.

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the harness of SimpleERP · Apache-2.0</sub></p>
