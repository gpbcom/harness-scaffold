<h1 align="center">🛠️ Technical documentation</h1>

<p align="center">
  <strong>How the engine is built, and how each adapter reaches its service with the least privilege it needs.</strong>
</p>

The technical documentation of **Harness-Scaffold**: the second half of the documentation site. It is not a code folder:
it holds Markdown pages and no source file, so this README has no badges and no code graph. It is specified in
[T11 Documentation](../specs/03-technical/t11-documentation/README.md) and filled from P9 of the
[roadmap](../specs/00-vision/roadmap/README.md) on. The four pages written so far each describe an adapter.

> [!NOTE]
> **Status:** the GitHub, GitHub Projects, GitLab and GitLab issues and boards adapters are documented. The other Git host, project-management and
> AI coding tool adapters, the engine's architecture and the guides for pack and adapter authors come with their phases
> of the roadmap.

## 📑 Table of contents

- [Overview](#-overview)
- [Business logic](#-business-logic)
- [How it works](#️-how-it-works)
- [Code graph](#️-code-graph)
- [Structure](#-structure)
- [Pages](#-pages)

## 🔭 Overview

The folder holds an entry page, [index.md](index.md), and one page per documented adapter in
[`adapters/`](adapters/github.md). The functional side, what users can do, is in
[`docs/specs/02-functional/`](../specs/02-functional/README.md) and in the [user manual](../manual/README.md).

| Page | Adapter | Specification |
| --- | --- | --- |
| [adapters/github.md](adapters/github.md) | The Git host adapter for GitHub, public or Enterprise Server | [REQ-T03-02](../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md) |
| [adapters/github-projects.md](adapters/github-projects.md) | The project-management adapter for GitHub Projects | [REQ-T04-02](../specs/03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md) |
| [adapters/gitlab.md](adapters/gitlab.md) | The Git host adapter for GitLab, on gitlab.com or self-managed | [REQ-T03-03](../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md) |
| [adapters/gitlab-issues.md](adapters/gitlab-issues.md) | The project-management adapter for GitLab issues and boards | [REQ-T04-04](../specs/03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md) |

Each page also answers [REQ-T08-05](../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md):
the least-privilege token scopes of the adapter.

## 💼 Business logic

- **A person grants no more than the engine uses.** Each adapter page lists the scopes (or the fine-grained permissions)
  its token needs, per feature, so a person can create a narrow token
  ([REQ-T08-05](../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).
- **A token is kept in the keyring, never in a file.** Each page names the credential (`github`, `gitlab`), the
  `hscaffold credentials set <name>` command and the `HSCAFFOLD_<NAME>_TOKEN` variable that overrides the keyring
  ([D19](../specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md),
  [REQ-T08-03](../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- **What a host cannot do is said, not hidden.** The GitLab page lists each degradation, its reason and what a person
  does instead, and the GitHub page tells the path of a pull request that changes `.github/workflows/`, which is handed
  to a person (`needs-person`).
- **An agent never takes the actions reserved to a person**, such as a merge or a release
  ([REQ-T08-04](../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
  The GitHub page lists the reserved operations.

## ⚙️ How it works

```mermaid
flowchart LR
    Engine[Engine] --> Interface[Git host interface I-T03-01]
    Engine --> PmInterface[Project-management interface I-T04-01]
    Interface --> GitHub[GitHub adapter]
    Interface --> GitLab[GitLab adapter]
    Interface -.-> Others[Other host adapters, to come]
    PmInterface --> Projects[GitHub Projects adapter]
    GitHub --> Page1[adapters/github.md]
    GitLab --> Page2[adapters/gitlab.md]
    Projects --> Page3[adapters/github-projects.md]
    GitLabIssues[GitLab issues and boards adapter] --> Page4[adapters/gitlab-issues.md]
    PmInterface --> GitLabIssues
    Page2 -->|checked by| T1[test_documentation.py]
    Page3 -->|checked by| T2[test_page.py]
    Page4 -->|checked by| T3[tests/contract/pm/gitlab/scope/test_page.py]
```

1. **A page is written beside the adapter it describes.** It follows the specification of the adapter, links the
   specification pages and states the code folder (`src/hscaffold/extension/adapter/git/github/`, `.../git/gitlab/`,
   `.../pm/github/`).
2. **Three pages are checked against the code.** [`tests/contract/git/host/gitlab/test_documentation.py`](../../tests/contract/git/host/gitlab/test_documentation.py)
   fails when a scope of `GitLabAdapter.NEEDED_SCOPES` or an operation of `DEGRADED_OPERATIONS` is missing from
   `gitlab.md`. [`tests/contract/pm/github/scope/test_page.py`](../../tests/contract/pm/github/scope/test_page.py)
   fails when the `Feature | Scopes` table of `github-projects.md` differs from `GitHubProjectAdapter.TOKEN_SCOPES`, or
   the page does not name the `github` credential and `HSCAFFOLD_GITHUB_TOKEN`. The GitHub page has no such test: it is
   read by a person. [`tests/contract/pm/gitlab/scope/test_page.py`](../../tests/contract/pm/gitlab/scope/test_page.py)
   fails when the `Feature | Scopes` table of `gitlab-issues.md` differs from `GitLabIssueAdapter.TOKEN_SCOPES`, or the
   page does not name the `gitlab` credential, the settings and the `epic` and `relates_to` terms.
3. **The site build checks the rest.** [`mkdocs.yml`](../../mkdocs.yml) lists `technical/index.md` and the three adapter
   pages under "Technical documentation", and [`tests/layout/documentation/test_site.py`](../../tests/layout/documentation/test_site.py)
   builds the site with `--strict`, requires each page to start with a `# ` title, and requires the navigation to list
   every `technical/adapters/*.md` found on disk: a new adapter page is added to `mkdocs.yml` or the test fails.
4. **Links to the specifications** are absolute GitHub URLs in `index.md`, `github.md` and `github-projects.md`, since
   `docs/specs/` is not part of the site. `gitlab.md` uses relative links, which work on GitHub.
5. **This README is not a page of the site.** `exclude_docs` leaves every `README.md` out.

## 🕸️ Code graph

> No code graph: this folder holds documentation pages and no code.

## 📁 Structure

```text
docs/technical/
├── README.md                  # This page
├── index.md                   # The entry point of the technical documentation
└── adapters/
    ├── github.md              # The GitHub Git host adapter and its least-privilege token scopes
    ├── github-projects.md     # The GitHub Projects adapter and the scopes of each feature
    ├── gitlab.md              # The GitLab adapter, its token scopes and its degradations
    └── gitlab-issues.md       # The GitLab issues and boards adapter and the scopes of each feature
```

## 📄 Pages

- [index.md](index.md): the entry point. It says the documentation is written in P9 and lists the four adapter pages.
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
