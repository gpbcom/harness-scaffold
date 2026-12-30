<h1 align="center">🛠️ Technical documentation</h1>

<p align="center">
  <strong>How the engine is built, how its interfaces are shaped, and how each adapter reaches its service with the least privilege it needs.</strong>
</p>

The technical documentation of **Harness-Scaffold**: the second half of the documentation site. It is not a code folder:
it holds Markdown pages and no source file, so this README has no badges and no code graph. It is specified in
[T11 Documentation](../specs/03-technical/t11-documentation/README.md) and written in P9 of the
[roadmap](../specs/00-vision/roadmap/README.md).

> [!NOTE]
> **Status:** the entry page, the architecture, the layout, the configuration, the coding rules, the four interface
> pages, the guides for pack and adapter authors and the four adapter pages are written. The other Git host, project-management
> and AI coding tool adapters come with their phases of the roadmap, and each adds its page here.

## 📑 Table of contents

- [Overview](#-overview)
- [Business logic](#-business-logic)
- [How it works](#️-how-it-works)
- [Code graph](#️-code-graph)
- [Structure](#-structure)
- [Pages](#-pages)

## 🔭 Overview

The folder holds the entry page, [index.md](index.md), and the pages of the site's technical part. They are of four kinds:
the architecture, the layout and the configuration of the engine; the interfaces that an adapter or a pack implements;
the guides that show an author how to write one; and one page per documented adapter in [`adapters/`](adapters/github.md).
The functional side, what users can do, is in [`docs/specs/02-functional/`](../specs/02-functional/README.md) and in the
[user manual](../manual/README.md).

| Page | Specification |
| --- | --- |
| [index.md](index.md) | [REQ-T11-04](../specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md) |
| [architecture.md](architecture.md) | [REQ-T11-04](../specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md) |
| [layout.md](layout.md) | [REQ-T11-04](../specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md) |
| [configuration.md](configuration.md) | [REQ-T11-04](../specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md) |
| [coding-rules.md](coding-rules.md) | [REQ-T11-04](../specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md) |
| [parity.md](parity.md) | [REQ-T06-19](../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) |
| [interfaces/language-pack.md](interfaces/language-pack.md) | [REQ-T11-04](../specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md) |
| [interfaces/git-host.md](interfaces/git-host.md) | [REQ-T11-04](../specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md) |
| [interfaces/pm-tool.md](interfaces/pm-tool.md) | [REQ-T11-04](../specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md) |
| [interfaces/ai-tool.md](interfaces/ai-tool.md) | [REQ-T11-04](../specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md) |
| [interfaces/capture.md](interfaces/capture.md) | [REQ-T12-08](../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) |
| [guides/pack.md](guides/pack.md) | [REQ-T11-05](../specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md) |
| [guides/adapter.md](guides/adapter.md) | [REQ-T11-05](../specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md) |
| [adapters/github.md](adapters/github.md) | [REQ-T03-02](../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md) |
| [adapters/github-projects.md](adapters/github-projects.md) | [REQ-T04-02](../specs/03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md) |
| [adapters/gitlab.md](adapters/gitlab.md) | [REQ-T03-03](../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md) |
| [adapters/gitlab-issues.md](adapters/gitlab-issues.md) | [REQ-T04-04](../specs/03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md) |

Each adapter page also answers [REQ-T08-05](../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md):
the least-privilege token scopes of the adapter.

## 💼 Business logic

- **A person grants no more than the engine uses.** Each adapter page lists the scopes (or the fine-grained permissions)
  its token needs, per feature, so a person can create a narrow token
  ([REQ-T08-05](../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).
- **A token is kept in the keyring, never in a file.** Each adapter page names the credential (`github`, `gitlab`), the
  `hscaffold credentials set <name>` command and the `HSCAFFOLD_<NAME>_TOKEN` variable that overrides the keyring
  ([D19](../specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md),
  [REQ-T08-03](../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- **What a host cannot do is said, not hidden.** The GitLab page lists each degradation, its reason and what a person
  does instead, and the GitHub page tells the path of a pull request that changes `.github/workflows/`, which is handed
  to a person (`needs-person`).
- **An agent never takes the actions reserved to a person**, such as a merge or a release
  ([REQ-T08-04](../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
  The GitHub page lists the reserved operations.
- **An adapter or a pack is written against its interface, never against another adapter.** The interface pages say what
  each contract requires, so a new tool or language is added without changing the engine
  ([REQ-T11-05](../specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    Index[index.md] --> Architecture[architecture.md]
    Index --> Layout[layout.md]
    Index --> Configuration[configuration.md]
    Index --> Coding[coding-rules.md]
    Index --> Parity[parity.md]
    Index --> Interfaces[interfaces/]
    Index --> Guides[guides/]
    Index --> Adapters[adapters/]
    Interfaces --> LanguagePack[language-pack.md]
    Interfaces --> GitHost[git-host.md]
    Interfaces --> PmTool[pm-tool.md]
    Interfaces --> AiTool[ai-tool.md]
    Guides --> PackGuide[guides/pack.md]
    Guides --> AdapterGuide[guides/adapter.md]
    GitHost --> GitHubPage[adapters/github.md]
    GitHost --> GitLabPage[adapters/gitlab.md]
    PmTool --> ProjectsPage[adapters/github-projects.md]
    PmTool --> GitLabIssuesPage[adapters/gitlab-issues.md]
    LanguagePack --> PackGuide
    GitHost --> AdapterGuide
    PmTool --> AdapterGuide
    Interfaces --> CapturePage[capture.md]
    CapturePage --> CaptureGuide[guides/adapter.md]
    AiTool --> AdapterGuide
    GitLabPage -->|checked by| T1[tests/contract/git/host/gitlab/test_documentation.py]
    ProjectsPage -->|checked by| T2[tests/contract/pm/github/scope/test_page.py]
    GitLabIssuesPage -->|checked by| T3[tests/contract/pm/gitlab/scope/test_page.py]
    PackGuide -->|checked by| T4[tests/contract/guide/test_pack.py]
    AdapterGuide -->|checked by| T5[tests/contract/guide/test_adapter.py]
    Index -->|checked by| T6[tests/layout/documentation/technical/test_link.py]
    Parity -->|checked by| T7[tests/e2e/parity/check/test_repository.py]
```

1. **The entry page leads to every page.** [`index.md`](index.md) lists the architecture, the layout, the configuration and
   the coding rules, then the four interfaces, the two guides and the four adapters, each with a one-line description and a
   relative link.
2. **The interface pages are the contracts.** [`interfaces/language-pack.md`](interfaces/language-pack.md),
   [`interfaces/git-host.md`](interfaces/git-host.md), [`interfaces/pm-tool.md`](interfaces/pm-tool.md) and
   [`interfaces/ai-tool.md`](interfaces/ai-tool.md), and [`interfaces/capture.md`](interfaces/capture.md) name the class each
   adapter, pack or driver implements and what it must do.
3. **The guides show the way to write one.** [`guides/pack.md`](guides/pack.md) and
   [`guides/adapter.md`](guides/adapter.md) walk an author from an empty package to a class that the engine finds through
   its registry. The tests of [`tests/contract/guide/`](../../tests/contract/guide/) run the code of those guides, so a
   guide that drifts from the code fails.
4. **The adapter pages are checked against the code.** [`tests/contract/git/host/gitlab/test_documentation.py`](../../tests/contract/git/host/gitlab/test_documentation.py)
   fails when a scope of `GitLabAdapter.NEEDED_SCOPES` or an operation of `DEGRADED_OPERATIONS` is missing from
   `gitlab.md`. [`tests/contract/pm/github/scope/test_page.py`](../../tests/contract/pm/github/scope/test_page.py)
   fails when the `Feature | Scopes` table of `github-projects.md` differs from `GitHubProjectAdapter.TOKEN_SCOPES`.
   [`tests/contract/pm/gitlab/scope/test_page.py`](../../tests/contract/pm/gitlab/scope/test_page.py) does the same for
   `gitlab-issues.md` and `GitLabIssueAdapter.TOKEN_SCOPES`. The GitHub page has no such test: it is read by a person.
5. **The layout tests check the site.** [`tests/layout/documentation/technical/`](../../tests/layout/documentation/technical/)
   checks each technical page: [`test_link.py`](../../tests/layout/documentation/technical/test_link.py) resolves every
   link and every backticked repository path or `hscaffold` name, and the other tests check the architecture and the
   interfaces. [`mkdocs.yml`](../../mkdocs.yml) lists every page under "Technical documentation", and
   [`tests/layout/documentation/test_site.py`](../../tests/layout/documentation/test_site.py) builds the site with `--strict`
   and requires the navigation to list the pages of this folder.
6. **Links are chosen by where they are read.** Site pages link code and root files by absolute GitHub URLs on `develop`,
   since `src/` and `docs/specs/` are not part of the site, and link other technical pages relatively. This README is not a
   page of the site: `exclude_docs` leaves every `README.md` out.

## 🕸️ Code graph

> No code graph: this folder holds documentation pages and no code.

## 📁 Structure

```text
docs/technical/
├── README.md                  # This page
├── index.md                   # The entry point of the technical documentation
├── architecture.md            # The layers of the engine and how a project plugs into them
├── layout.md                  # The repository layout: the package, its tests and its docs
├── configuration.md           # The harness.yaml file, its keys and their defaults
├── coding-rules.md            # The rules the engine's code follows, from AGENT.md
├── parity.md                  # The parity checklist: each bootstrap item, its engine feature and its test
├── interfaces/
│   ├── language-pack.md       # The language pack interface
│   ├── git-host.md            # The Git host interface
│   ├── pm-tool.md             # The project-management tool interface
│   ├── ai-tool.md             # The AI coding tool interface
│   └── capture.md             # The capture interface
├── guides/
│   ├── pack.md                # How to write a language pack
│   └── adapter.md             # How to write an adapter
└── adapters/
    ├── github.md              # The GitHub Git host adapter and its least-privilege token scopes
    ├── github-projects.md     # The GitHub Projects adapter and the scopes of each feature
    ├── gitlab.md              # The GitLab adapter, its token scopes and its degradations
    └── gitlab-issues.md       # The GitLab issues and boards adapter and the scopes of each feature
```

## 📄 Pages

- [index.md](index.md): the entry point. It lists every technical page, grouped as architecture, interfaces, guides and
  adapters, each with a one-line description.
- [architecture.md](architecture.md): the layers `command`, `module`, `engine`, `extension`, `core` and `model`, and the
  packages each one may use.
- [layout.md](layout.md): the single package `hscaffold`, the folders of `src/hscaffold/`, `tests/` and `docs/`, and where
  each kind of file goes.
- [configuration.md](configuration.md): the complete `harness.yaml` example, what each top-level key holds, its default
  and the model that validates it.
- [coding-rules.md](coding-rules.md): the rules of `AGENT.md` that the engine follows, and the reversed rule of a command
  line.
- [parity.md](parity.md): the parity checklist of the bootstrap harness, one row per rule, command and script, with its
  engine feature, its test and its state, and the rows that still fail.
- [interfaces/language-pack.md](interfaces/language-pack.md), [interfaces/git-host.md](interfaces/git-host.md),
  [interfaces/pm-tool.md](interfaces/pm-tool.md), [interfaces/ai-tool.md](interfaces/ai-tool.md) and
  [interfaces/capture.md](interfaces/capture.md): the contract of each kind of extension, its class and its methods.
- [guides/pack.md](guides/pack.md) and [guides/adapter.md](guides/adapter.md): a step-by-step walk from an empty package
  to a pack or an adapter that passes the contract tests.
- [adapters/github.md](adapters/github.md): configuration (`git.host`, `git.repository`, `git.site`,
  `git.automerge-label`), capabilities (every capability of the interface but `pipeline`), the credential, the classic
  scopes `repo` and `workflow` and the fine-grained permissions, automerge, the `needs-person` path, the operations
  reserved to a person, the errors and rate limits (a `429`, or a `403` without quota or with `Retry-After`: at most 3
  retries and a wait of at most 60 seconds), and the recorded API its tests replay.
- [adapters/github-projects.md](adapters/github-projects.md): the credential, the scopes per feature (`board` needs
  `project`, `issues` needs `repo`, or `public_repo` for a public repository), what `check_access` reports, what the
  project's Status field must hold, and the guarantees that an assignee is never changed and the token never leaks.
- [adapters/gitlab.md](adapters/gitlab.md): the table of GitLab objects (merge request, merge when the pipeline
  succeeds, job, protected branch, Markdown issue template), configuration, credential (the same token serves the GitLab
  project-management adapter), the scope `api` and the project role of each feature, what `hscaffold doctor` reports, the
  seven degradations and the notes of `read_branch_protection`.
- [adapters/gitlab-issues.md](adapters/gitlab-issues.md): the configuration (`project-management.tool`, `.site`, `.project`,
  `.columns`), the credential `gitlab`, the scope `api` of each feature (`board`, `epics`, `issues`), how the board, items,
  moves, milestones and assignees map to GitLab, the `epic` and `is_blocked_by` links (or `relates_to`), what
  `check_access` reports, and the notes that keep a person's assignee and labels.

<p align="center"><sub>Part of <a href="../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
