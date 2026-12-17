<p align="center">
  <h1 align="center">🪣 <code>bitbucket/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Bitbucket Cloud REST 2.0" src="https://img.shields.io/badge/Bitbucket-REST%202.0-0052CC?logo=bitbucket&logoColor=white">
  <img alt="Standard library HTTP" src="https://img.shields.io/badge/HTTP-standard%20library-555555">
  <img alt="Licence AGPL-3.0" src="https://img.shields.io/badge/licence-AGPL--3.0-663399">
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
> recorded Bitbucket API, not the live service. The pipeline file `bitbucket-pipelines.yml` comes with tickets `T4.07`
> and `T4.17` of phase P4.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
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

## ⚙️ How it works

`BitbucketAdapter` only composes its helpers. Each helper takes the one `BitbucketApi` client, which makes the HTTP
calls and maps their failures.

```mermaid
flowchart LR
    engine[Engine] --> adapter[BitbucketAdapter]
    adapter --> api[BitbucketApi]
    adapter --> accounts[BitbucketAccounts]
    adapter --> branches[BitbucketBranches]
    adapter --> pulls[BitbucketPullRequests]
    adapter --> statuses[BitbucketStatuses]
    adapter --> restrictions[BitbucketRestrictions]
    accounts --> api
    branches --> api
    pulls --> api
    statuses --> api
    restrictions --> api
    api --> bitbucket[(Bitbucket Cloud API 2.0)]
    adapter -. degraded operation .-> degradation[Degradation, no call]
```

1. **The adapter is built.** `BitbucketAdapter` takes the Git configuration and builds one `BitbucketApi` for its
   repository and site, then the five helpers on it, in [`bitbucket.py`](bitbucket.py).
2. **The token is read.** `BitbucketApi` takes the token from the environment variable `HSCAFFOLD_BITBUCKET_TOKEN`
   first, then from the keyring, in [`api/api.py`](client/client.py). Without one, the call stops with an unauthorised
   error that names the command to set it.
3. **The call is made.** `BitbucketApi` sends the request with the standard library, only to `http` or `https`
   addresses, and retries a rate-limited call after the wait the host gives. Paged answers are read page by page.
4. **The failure is mapped.** A `401` or a `403` becomes `SEGitHostUnauthorizedError`, a `404` becomes
   `SEGitHostNotFoundError`, a `5xx` or an unreachable host becomes `SEGitHostUnreachableError`, a `429` that lasts
   through every try becomes `SEGitHostRateLimitedError`, and any other status or a non-JSON answer becomes
   `SEGitHostRefusedError`. All of them are members of the `SEGitHost*Error` family
   ([`model/git/exception/`](../../../../model/extension/adapter/git/exception/)).
5. **The helper answers.** `BitbucketAccounts` reads the account behind the token and checks its scopes against
   `NEEDED_SCOPES`, in [`account/account.py`](reader/reader.py). `BitbucketBranches` lists and deletes branches, in
   [`branch/branch.py`](reader/branch/branch.py). `BitbucketPullRequests` opens, reads, lists and merges pull
   requests, and reads their approvals, in [`pull/pull.py`](reader/pull/pull.py). `BitbucketStatuses` reads the build statuses of a reference, in
   [`status/status.py`](reader/status/status.py). `BitbucketRestrictions` reads and writes the branch restrictions, in
   [`restriction/restriction.py`](reader/restriction/restriction.py).
6. **A degradation is built.** For an operation Bitbucket cannot do, `_degraded` takes the reason and the alternative
   from `REASONS` and `INSTEAD` and returns a `Degradation` through `degrade`, with no network call, in
   [`bitbucket.py`](bitbucket.py).

### Operations Bitbucket cannot do

Each of these operations returns a degradation. The reason and the alternative are the adapter's `REASONS` and
`INSTEAD` entries, so the text the person reads is the text the code returns.

| Operation | Why Bitbucket cannot do it | Degradation: what is done instead |
| --- | --- | --- |
| `push_branch` | The API takes no push | Run `git push --set-upstream origin <branch>` |
| `ensure_label` | Bitbucket pull requests have no labels | The pull request will not merge by itself |
| `label_pull_request` | Bitbucket pull requests have no labels | The pull request will not merge by itself |
| `enable_automerge` | No automerge of a pull request through the API | The pipeline of the project or a person merges once the checks pass |
| `milestones` | Bitbucket has no milestones | The project-management tool keeps them |
| `close_milestone` | Bitbucket has no milestones | The project-management tool keeps them |
| `create_issue` | Bitbucket reads no issue form | The issue goes to the project-management tool |
| `issue_form_files` | Bitbucket reads no issue form | The issue goes to the project-management tool |
| `pipeline_files` | This adapter does not render `bitbucket-pipelines.yml` | The `bitbucket-pipelines.yml` of the project is kept as it is |
| `start_workflow` | This adapter starts no pipeline | A person starts the pipeline in Bitbucket |
| `follow_run` | This adapter starts no pipeline | A person follows the pipeline in Bitbucket |
| `create_release` | Bitbucket has no releases | A person tags the release in Bitbucket |

Two more degrade without a failure of the call: `read_branch_protection`, when the token may not read the branch
restrictions (a person reads them in the repository settings), and `set_branch_protection`, when signed commits are
asked for, since Bitbucket Cloud has no signed-commit restriction (the other restrictions are set).

## 🕸️ Code graph

![graphify graph of bitbucket](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `BitbucketAdapter` (37 edges),
`BitbucketApi` (27), `BitbucketPullRequests` (18), `BitbucketStatuses` (12) and `BitbucketAccounts` (9); the
[graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/bitbucket
```

## 📁 Structure

```text
src/hscaffold/extension/adapter/git/bitbucket/
├── README.md               # This page
├── __init__.py             # The package of the adapter
├── bitbucket.py            # BitbucketAdapter: composes the helpers, degrades what Bitbucket cannot do
├── client/
│   └── client.py           # BitbucketApi: the HTTP client, the token and the error mapping
└── reader/
    ├── reader.py           # BitbucketAccounts: the token's account, lookups and the scopes
    ├── branch/
    │   └── branch.py       # BitbucketBranches: list and delete branches
    ├── pull/
    │   └── pull.py         # BitbucketPullRequests: open, read, list and merge pull requests, read approvals
    ├── restriction/
    │   └── restriction.py  # BitbucketRestrictions: read and write the branch restrictions
    └── status/
        └── status.py       # BitbucketStatuses: build statuses of a reference or a pull request
```

## 🔧 Configuration

The adapter reads the `git` section of the harness configuration: `git.host` set to `bitbucket`, `git.site`, and
`git.repository` as `<workspace>/<slug>`. The rows are in [`model/config/`](../../../../model/core/config/README.md).

The token is not in the configuration. It comes from one of two places, in this order:

1. the environment variable `HSCAFFOLD_BITBUCKET_TOKEN`;
2. the keyring, once it is set with `hscaffold credentials set bitbucket`.

The least-privilege scopes the token needs are the ones of `BitbucketAccounts.NEEDED_SCOPES`: `account`,
`pullrequest:write`, `repository:admin` and `repository:write`. The `account` scope reads the account behind the token,
`pullrequest:write` opens and merges pull requests, `repository:write` deletes branches, and `repository:admin` reads
and writes the branch restrictions. The adapter reports the scopes the
token holds next to the ones it needs, through `check_access`.

## 🚀 Usage

The engine builds the adapter from the `git.host` value `bitbucket`, through
[`host_resolver.py`](../../lookup/lookup.py). To check the token and its scopes, a person runs the access check the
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

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of SimpleERP's ticket harness · AGPL-3.0</sub></p>
