<p align="center">
  <h1 align="center">🦊 <code>gitlab/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence AGPL-3.0" src="https://img.shields.io/badge/licence-AGPL--3.0-663399">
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
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🔧 Configuration](#-configuration)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`gitlab/` is one of the Git host adapters of [`adapter/git/`](../README.md). The engine never calls GitLab itself: it
calls the **Git host interface**, [I-T03-01](../../../../../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md),
and the adapter named by `git.host: gitlab` answers it through the GitLab REST API v4. The adapter is selected by the
configuration of the project, `harness.yaml`, through the host resolver of [`adapter/git/`](../../lookup/lookup.py).

Who uses it: the people who run the harness on a GitLab project, through the tickets and the commands of the engine,
and the agents that open, label, merge and read merge requests on their behalf. The adapter serves the first release of
the Git hosts ([D5](../../../../../../docs/specs/06-decisions/product/d5-git-hosts-of-the-first-release.md)), next to GitHub
and Bitbucket.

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

## ⚙️ How it works

```mermaid
sequenceDiagram
    autonumber
    participant Engine as Engine command
    participant Adapter as GitLabAdapter
    participant Reader as MergeRequestReader
    participant Api as GitLabApi
    participant Store as Credential store
    participant GitLab as GitLab REST API v4

    Engine->>Adapter: open_pull_request(branch, base, title, body)
    Adapter->>Adapter: find_pull_request(branch)
    Adapter->>Api: post("open_pull_request", /merge_requests)
    Api->>Store: read the token (first call only)
    Api->>GitLab: POST /projects/{path}/merge_requests, PRIVATE-TOKEN header
    alt 429 rate limit
        GitLab-->>Api: 429 and Retry-After
        Api->>GitLab: retry, at most RETRY_MAX times
    end
    GitLab-->>Api: 201 merge request
    Api-->>Adapter: parsed JSON object
    Adapter->>Reader: to_pull_request(object, [], [])
    Reader-->>Adapter: PullRequest
    Adapter-->>Engine: PullRequest
```

The adapter, in the order an operation runs:

1. **The interface.** [`GitLabAdapter`](gitlab.py) subclasses `GitHostAdapter` of [`adapter/git/`](../host.py). It has
   one method per operation of the interface, and a `CAPABILITIES` set that is every capability but `PIPELINE`.
2. **The client.** [`GitLabApi`](client/client.py) makes every call with the standard library. It builds the address from
   `git.site` (`https://gitlab.com` by default) and `/api/v4`, percent-encodes the project path, and reads the token from
   the credential store at the first call. A paginated read goes through `get_all`, a page of `PAGE_SIZE_ITEMS` at a time.
   A rate limit is retried at most `RETRY_MAX` times, and only addresses of `http` or `https` are opened.
3. **The readers.** Each reader turns one GitLab object into the engine's models, and nothing else:
   [`MergeRequestReader`](reader/request.py) for merge requests and approvals,
   [`PipelineJobReader`](reader/job.py) for the jobs of a pipeline as checks,
   [`ProtectedBranchReader`](reader/protection/protection.py) for the protected branch with its approval and push rules, and
   [`GitLabAccountReader`](reader/reader.py) for the account of the token and the accounts that are found.
4. **The operations.** Each operation checks its answer with `_object` or `_first`, and asks the client for the
   path it needs. `open_pull_request` opens the merge request, or returns the open one of the branch. `enable_automerge`
   sets `merge_when_pipeline_succeeds`. `check_status` reads the jobs of the latest pipeline of a ref. `read_branch_protection`
   and `set_branch_protection` read and write the protected branch.
5. **The degradations.** The operations of `DEGRADED_OPERATIONS` may return a `Degradation` instead of their answer.
   A degradation that the adapter always has makes no network call. Any other one is the answer GitLab gives when it
   refuses the call, with the reason and the step to take.
6. **Errors.** A refused call raises an error of the Git host family
   (`SEGitHostRefusedError`, `SEGitHostUnauthorizedError`, `SEGitHostNotFoundError`), naming the operation and the
   action to take. The token is never in an error. The adapter logs the failure at `ERROR` before it raises the error, and logs the
   name of the error, never its value.

## 🕸️ Code graph

![graphify graph of gitlab](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and
a dashed edge a link graphify inferred rather than read. Its most connected nodes are the adapter and its client. The
[graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/gitlab
```

## 📁 Structure

```text
gitlab/
├── .graphify/             # The code graph and its report
├── README.md              # This page
├── gitlab.py              # GitLabAdapter: the Git host interface on the GitLab REST API
├── client/
│   └── client.py          # GitLabApi: the REST calls, the token, the retries and the pages
└── reader/
    ├── job.py             # PipelineJobReader: the jobs of a pipeline, as checks
    ├── reader.py          # GitLabAccountReader: the account of the token and other accounts
    ├── request.py         # MergeRequestReader: merge requests and approvals
    └── protection/
        └── protection.py  # ProtectedBranchReader: a protected branch and its rules
```

## 🔧 Configuration

| Key | Value | Use |
| --- | --- | --- |
| `git.host` | `gitlab` | Selects this adapter |
| `git.site` | The address of the instance, such as `https://gitlab.com` | Where the calls go |
| `git.repository` | The project path, such as `group/name` | The project the calls act on |
| `git.automerge-label` | The label that marks a merge request for automerge | Labels the merge requests |

The token is the credential `gitlab`, set with `hscaffold credentials set gitlab`, or the environment variable
`HSCAFFOLD_GITLAB_TOKEN` when it is set. Its scopes are listed in [the GitLab adapter page](../../../../../../docs/technical/adapters/gitlab.md#token-scopes).

## ✅ Testing

The adapter is tested against a recorded GitLab API, with no network: the contract suite of
[`tests/contract/git/host/gitlab/`](../../../../../../tests/contract/git/host/gitlab/) starts a stand-in server that replays
its cassette, and runs the Git host checks on `GitLabAdapter`.

```bash
uv run --package hscaffold pytest tests/contract/git/host/gitlab -n 2
```

## 📖 Related documentation

- [GitLab adapter](../../../../../../docs/technical/adapters/gitlab.md): the operations, the configuration, the token scopes
  and the degradations, for the people who run the adapter.
- [t03-git-host-adapters](../../../../../../docs/specs/03-technical/t03-git-host-adapters/README.md): the requirements and
  the interface of the Git host adapters, including [REQ-T03-03](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md).
- [D5](../../../../../../docs/specs/06-decisions/product/d5-git-hosts-of-the-first-release.md): the Git hosts of the first release.
- [Roadmap](../../../../../../docs/specs/00-vision/roadmap/README.md): the ticket that builds this adapter.

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the harness of SimpleERP · AGPL-3.0</sub></p>
