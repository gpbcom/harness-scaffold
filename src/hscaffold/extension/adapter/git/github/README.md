<p align="center">
  <h1 align="center">🐙 <code>github/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="GitHub REST and GraphQL" src="https://img.shields.io/badge/GitHub-REST%20%2B%20GraphQL-181717?logo=github&logoColor=white">
  <img alt="Standard library HTTP" src="https://img.shields.io/badge/HTTP-standard%20library-555555">
  <img alt="Licence AGPL-3.0" src="https://img.shields.io/badge/licence-AGPL--3.0-663399">
</p>

<p align="center">
  <b>The GitHub adapter</b> is the first <b>Git host adapter</b> of Harness-Scaffold. It implements the Git host
  interface on the GitHub API, public GitHub or an Enterprise Server, with the **token** of the credential store. It
  opens **pull requests** with their **automerge** label, reads the **check status** of each commit, sets **branch
  protection**, starts **workflows** and ships the **issue forms** of the harness. The **reserved operations** stay
  with a person.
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
[`docs/technical/`](../../../../../../docs/technical/README.md) (the adapters page of this folder is to come)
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
- **Automerge is native when GitHub allows it.** When the repository has native auto-merge, it is turned on for the
  pull request. Otherwise the `automerge` label is applied, and the project's own workflow merges once the checks pass
  ([REQ-T03-06](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)).
- **A change to the CI files is never merged by a token that cannot.** When a pull request changes `.github/workflows/`
  and the token lacks the right to merge it, the adapter labels it `needs-person` and says why in a comment, so that a
  person takes it ([REQ-T03-02](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md)).
- **A check is judged by its latest run.** An older failed run of the same check does not block a pull request that a
  later run has passed.
- **A missing or refused token says how to fix it, and never shows its value.** The error names the credential and the
  command that sets it ([D19](../../../../../../docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md)).

## ⚙️ How it works

The engine calls one operation of `GitHubAdapter`. The adapter reads the state through `GitHubClient`, which sends the
REST or GraphQL call with the token of the store, and `GitHubAnswer` turns GitHub's body into the models of the engine.
The diagram follows an `open_pull_request`, the most used operation.

```mermaid
sequenceDiagram
    autonumber
    participant Engine as Engine (ticket run)
    participant Adapter as GitHubAdapter
    participant Client as GitHubClient
    participant Answer as GitHubAnswer
    participant GitHub as GitHub API

    Engine->>Adapter: open_pull_request(branch, base, title, body)
    Adapter->>Client: GET the open pulls of the branch
    Client->>GitHub: request with the bearer token
    GitHub-->>Client: open pull requests
    Client-->>Adapter: body
    Adapter->>Answer: pull_request(body)
    alt a pull request is already open for the branch
        Answer-->>Adapter: PullRequest, returned as it is or with the label
    else none is open
        Adapter->>Client: POST the new pull request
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
   [`templates/form/`](templates/form/): [`bug-report.yml`](templates/form/bug-report.yml) and
   [`feature-request.yml`](templates/form/feature-request.yml). They are copied to `.github/ISSUE_TEMPLATE/` of a
   repository, and each carries a warning never to paste a secret.
10. **The adapter is found by name.** [`pyproject.toml`](../../../../../../pyproject.toml) declares it in the
    `hscaffold.git_hosts` entry-point group as `github = "hscaffold.extension.adapter.git.github.github:GitHubAdapter"`. The
    registry lists it by its `git.host` value, and checks it against `GitHostAdapter.CONTRACT`.

## 🕸️ Code graph

![graphify graph of src/hscaffold/extension/adapter/git/github](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out. Each node is a class, a method or a template key, coloured by its community. An edge is a call or an inheritance,
and a dashed edge is a link graphify inferred rather than read.

Its most connected nodes are `GitHubAdapter`, `GitHubAnswer` and `GitHubClient`. `GitHubAdapter` is
the bridge between the client and the answer reader, so a change to either one reaches the public operations. The full
[graph report](.graphify/GRAPH_REPORT.md) lists its communities. The graph is redrawn with:

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/github
```

## 📁 Structure

```text
github/
├── .graphify/
│   ├── GRAPH_REPORT.md          # Its communities and god nodes
│   └── graph.svg                # The code graph of this folder
├── README.md                    # This page
├── __init__.py                  # The package, with no code of its own
├── github.py                    # GitHubAdapter: the Git host operations, the reserved ones and the automerge label
├── client/
│   ├── __init__.py              # The package, with no code of its own
│   └── client.py                # GitHubClient: the REST and GraphQL calls, the token, the retries and the errors
├── reader/
│   ├── __init__.py              # The package, with no code of its own
│   └── reader.py                # GitHubAnswer: GitHub's bodies read into the engine's models
└── templates/
    └── form/
        ├── bug-report.yml       # The bug report issue form, copied to .github/ISSUE_TEMPLATE/
        └── feature-request.yml  # The feature request issue form
```

## 🔧 Configuration

The adapter is configured in the `git` section of `harness.yaml`, and its token is never written there:

| Key | Holds | Default |
| --- | --- | --- |
| `git.host` | The adapter's identifier, `github` | `github` |
| `git.site` | The address of the host, for an Enterprise Server. Public GitHub when it is not an Enterprise address | `https://github.com` |
| `git.repository` | The repository, as `owner/name` | none |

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
  <sub>Harness-Scaffold, the GitHub adapter. Licensed under AGPL-3.0.</sub>
</p>
