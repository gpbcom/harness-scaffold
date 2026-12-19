<p align="center">
  <h1 align="center">⚙️ <code>workflows/</code></h1>
</p>

<p align="center">
  <img alt="GitHub Actions" src="https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white">
  <img alt="Python 3.11" src="https://img.shields.io/badge/python-3.11-3776AB?logo=python&logoColor=white">
  <img alt="Platforms" src="https://img.shields.io/badge/platforms-Windows%20%C2%B7%20macOS%20%C2%B7%20Linux-555">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The workflows</b> run the <b>checks</b> of <b>Harness-Scaffold</b> on pull requests, pushes, a nightly timer and
  by hand, keep the <b>GitFlow</b> branches in order, and <b>merge</b> a pull request once its checks pass. Nothing
  here runs the engine for a user.
</p>

> [!NOTE]
> **Status:** four workflows exist: `ci.yml` (T0.03, with `freeze` from T0.10, `typescript-pack` from T2.03 and
> `keyring` from T4.01), `gitflow.yml` and `automerge.yml` (TKT-15), and `package-binaries.yml` (T9.01), which builds
> the frozen binaries on each system and uploads their archives. Attaching the archives to a release is T9.07. `automerge.yml` already handles a `release/` or
> `hotfix/` pull request to `master` (TKT-26), but the `release.yml` that opens it is not in this folder, and the
> release pipeline of the install channels is **Proposed** for P9.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder holds the four GitHub Actions workflows of the repository. Maintainers read it, and every pull request runs
through it. It sits in `.github/` beside `scripts/` (`bootstrap_ci/`, and `releases/close_done.py` that `automerge.yml`
calls), in the [repository layout](../../docs/specs/03-technical/repository-layout.md). Its tests are `tests/ci/workflows/`, which run
the `scope` and `rules` scripts under bash, and `tests/packaging/freeze/` and `tests/core/credential/real/keyring/`,
which the jobs run for real.

| Workflow | Name | Runs on | Jobs |
| --- | --- | --- | --- |
| [`ci.yml`](ci.yml) | `CI` | `pull_request`, `push` to `develop` and `master`, `schedule` (`17 3 * * *`, UTC), `workflow_dispatch` | `scope`, `checks`, `harness`, `freeze`, `typescript-pack`, `keyring` |
| [`gitflow.yml`](gitflow.yml) | `gitflow` | `pull_request` of type `opened`, `edited`, `reopened`, `synchronize` | `rules` |
| [`automerge.yml`](automerge.yml) | `automerge` | `workflow_run` of `CI` or `gitflow`, type `completed` | `merge` |
| [`package-binaries.yml`](package-binaries.yml) | `Package binaries` | `pull_request` and `push` to `develop` and `master` touching `packaging/`, `src/`, `tests/packaging/`, `pyproject.toml`, `uv.lock` or the workflow, `workflow_dispatch` | `binary` |

| Delivers | Specification |
| --- | --- |
| Frozen binaries for every platform, built in CI | [REQ-T10-01](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) |
| The install channels the binaries are shipped through | [D17](../../docs/specs/06-decisions/distribution/d17-install-channels.md) |
| The whole distribution technical capability | [T10](../../docs/specs/03-technical/t10-distribution/README.md) |
| Credentials kept in the operating system's keyring | [REQ-T08-01](../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md) |
| The keyring, with environment variables as the override | [D19](../../docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md) |
| The Python pack tested with its `poetry` variant | [REQ-T02-02](../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md), [REQ-T02-05](../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) |
| The TypeScript pack built and tested | [REQ-T02-03](../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md) |

## 💼 Business logic

- **The minutes are spent where they find faults (D42).** A pull request runs on Linux with Python 3.11 only, and only
  the jobs whose inputs it changed. Windows, macOS and Python 3.14 run at night, at a release or a hotfix, on a push to
  `master`, by hand, and on a pull request labelled `full-matrix`. This is how the engine is still checked on three
  systems ([NFR-PLAT-02](../../docs/specs/05-non-functional/platforms.md),
  [NFR-PLAT-09](../../docs/specs/05-non-functional/platforms.md)) without paying for them on every push.
- **The nightly run does nothing when nothing changed.** `scope` looks for a commit of the last 25 hours and turns the
  `code` and `harness` outputs off when there is none.
- **A missing tool fails in CI and skips on a laptop.** The generated Python project test fails when a toolchain
  program is missing and the `CI` variable is set, and skips otherwise. This is why `checks` installs Poetry.
- **Binaries are built where they run, and kept only when needed.** `freeze` builds on each system, never
  cross-compiled ([REQ-T10-01](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)).
  It uploads an artefact only for a release, a hotfix, a push to `master` or a run by hand, kept 7 days.
- **The keyring is tested for real.** `keyring` runs the save, read and delete round trip against Keychain, Credential
  Manager and a Secret Service on Linux ([D19](../../docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md)).
- **Every pull request follows GitFlow.** `gitflow.yml` refuses a branch outside `feature/`, `bugfix/`, `release/`,
  `hotfix/`, `master` and `dependabot/`, a wrong base, and a ticket pull request whose title lacks its ID (TKT-15).
- **A person merges a change to the workflows.** GitHub never lets `GITHUB_TOKEN` change `.github/workflows/`, so
  `automerge.yml` labels such a pull request `needs-person` instead of merging it (TKT-15).
- **Every change to the engine's packaging is built for the three systems.** `package-binaries.yml` runs its `binary`
  job on Linux, Windows and macOS whenever the packaging, the engine's code or its lock changes, so a broken freeze
  shows before a release ([REQ-T10-01](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)).
- **Only a release or a hotfix reaches `master`**, merged with the `RELEASE_TOKEN` secret (TKT-26).

## ⚙️ How it works

```mermaid
flowchart TD
    pr[Pull request, push, night, by hand] --> scope[ci.yml scope]
    pr --> rules[gitflow.yml rules]
    scope -->|code| checks[checks]
    scope -->|code| freeze[freeze]
    scope -->|code| tspack[typescript-pack]
    scope -->|code| keyring[keyring]
    scope -->|harness| harness[harness]
    freeze --> artefact[(hscaffold-os-arch, 7 days)]
    pbpr[Pull request or push touching the engine, or by hand] --> binary[package-binaries.yml binary]
    binary --> archive[(hscaffold-os-arch, 7 days)]
    checks --> done{workflow_run completed, success}
    harness --> done
    rules --> done
    done --> merge[automerge.yml merge]
    merge -->|develop| dev[merge commit, close_done.py, delete branch]
    merge -->|master| rel[merge, tag, GitHub release, way back to develop]
    merge -->|changes workflows| person[label needs-person]
```

Every workflow sets `permissions: contents: read` at the top, and only the `merge` job of `automerge.yml` raises it. `ci.yml` has `concurrency` group `ci-<ref>` with
`cancel-in-progress: true`, so a new push cancels the run before it. `automerge.yml` has group
`automerge-<head branch>` with `cancel-in-progress: false`, so a merge in progress is never cut.

### 1. `ci.yml`, job `scope`

Runs on `ubuntu-slim`, 5 minutes, after a checkout of depth 2 (a pull request's merge commit and its first parent). It
reads `EVENT`, `HEAD_REF`, `BASE_REF` and the pull request labels, and writes five outputs: `code`, `harness`,
`checks`, `systems` and `upload`.

| Event | Rule |
| --- | --- |
| `pull_request` | `full` and `upload` turn on for a `release/*` or `hotfix/*` head. `full` turns on for a base of `master` or the label `full-matrix`. `code` and `harness` start false and are set from `git diff --name-only HEAD^1 HEAD` |
| `schedule` | `full` is on. `code` and `harness` go false when no commit is newer than 25 hours |
| `workflow_dispatch` | `full` and `upload` are on |
| `push` | on `master`, `full` and `upload` are on. On `develop`, neither |

`code` is true for a changed `*.py` or `*.py.txt`, and for any file but `docs/specs/*`, `docs/tickets/*`,
`docs/harness/*`, `.claude/*` and `.githooks/*`. `harness` is true for a change under `.claude/`, `.github/`,
`.githooks/`, `.vscode/`, `tests/harness/`, `tests/ci/`, `tests/convention/`, for `.gitignore`, `docs/harness/*`,
`AGENT.md`, `CLAUDE.md`, `README.md`, `pyproject.toml`, `uv.lock`, and for any path named as an enforcer in
`.claude/rules/enforcement.json` (read with `jq`). With `full` off, `checks` is Ubuntu with Python 3.11 and `systems`
is `["ubuntu-latest"]`. With `full` on, `checks` adds macOS and Windows on 3.11 and Ubuntu on 3.14, and `systems` lists
the three systems. A push to `develop` or any other event outside the table leaves `code` and `harness` true.

### 2. `ci.yml`, job `checks`

Needs `scope`, runs when `code` is `true`, matrix from `scope`, `fail-fast: false`, 20 minutes. Steps, in order, any of
which fails the job: `uv sync --locked`; `uv run ruff check .`; `uv run ruff format --check .`;
`uv run mypy src tests --exclude "^tests/(harness|ci)/"`; `pipx install poetry`; `uv run pytest -n 2 --ignore=tests/harness --ignore=tests/ci`.
`astral-sh/setup-uv@v6` sets the Python and the cache.

### 3. `ci.yml`, job `harness`

Needs `scope`, runs when `harness` is `true`, Ubuntu with Python 3.13 (the bootstrap harness is written for it), 30
minutes. The checkout is shallow on purpose, so the scripts are shown to run without `develop` (TKT-24). It sets the Git
identity to the `github-actions[bot]` account, then runs `uv run pytest -n 2 tests/harness tests/ci`.

### 4. `ci.yml`, job `freeze`

Needs `scope`, runs when `code` is `true`, over `systems`, Python 3.11, 30 minutes, `fail-fast: false`. Steps:
`uv sync --locked --group freeze --no-editable`; `uv run --no-sync python packaging/freeze/freeze_setup.py` (id
`freeze`); `uv run --no-sync pytest tests/packaging/freeze` with `HSCAFFOLD_FROZEN_BUILD=build/freeze`; then
`actions/upload-artifact@v4` of `build/freeze` as `hscaffold-<runner.os>-<runner.arch>`, only when
`always() && steps.freeze.outcome == 'success' && needs.scope.outputs.upload == 'true'`, with
`if-no-files-found: error` and `retention-days: 7`.

### 5. `ci.yml`, job `typescript-pack`

Needs `scope`, `code` true, over `systems`, 40 minutes, `fail-fast: false`, env `HSCAFFOLD_NODE_PROJECTS=1`. Sets up uv
(Python 3.11), `pnpm/action-setup@v4` (pnpm 10) and `actions/setup-node@v4` (Node 22), runs `uv sync --locked`. On Linux
only it runs `npx --yes playwright@1.65.2 install-deps chromium`. It then runs
`pytest tests/extension/pack/typescript -n 2 --ignore=tests/extension/pack/typescript/generated/project`, and the
generated projects apart with `pytest tests/extension/pack/typescript/generated/project tests/module/ticket/done/check/project/test_typescript.py -p no:xdist` (the second file runs the done check of T5.08 on a generated TypeScript project), because the
projects' end-to-end servers share one port. Without the variable, the generated-project test skips; with it, a missing
`node`, `npm`, `npx` or `pnpm` fails.

### 6. `ci.yml`, job `keyring`

Needs `scope`, `code` true, over `systems`, 15 minutes, `fail-fast: false`, env `HSCAFFOLD_REAL_KEYRING=1`. After
`uv sync --locked`, on Linux it runs `sudo apt-get update && sudo apt-get install -y gnome-keyring dbus-x11`, then
`dbus-run-session -- bash -c "echo -n 'ci' | gnome-keyring-daemon --unlock --components=secrets && uv run pytest tests/core/credential/real/keyring -p no:xdist"`.
On macOS and Windows it runs the same pytest directly. The test skips unless the variable is set.

### 7. `gitflow.yml`, job `rules`

Runs on `ubuntu-slim`, 5 minutes. The branch, base and title come through `env`, never interpolated into the script.
`fail` prints `::error::` and exits 1.

| Head branch | Base must be |
| --- | --- |
| `feature/*`, `bugfix/*` | `develop` |
| `release/*`, `hotfix/*` | `master` or `develop` |
| `master` | `develop` |
| `dependabot/*` | `develop` |
| anything else | always refused |

A head `feature/T<n>.<nn>` needs a title starting `<ID>:` or `<ID> `. A head `feature/tickets` needs a title matching
`^(T[0-9]+\.[0-9]{2}: |Tickets T[0-9]+\.[0-9]{2})`.

### 8. `package-binaries.yml`, job `binary`

Runs on `ubuntu-latest`, `windows-latest` and `macos-latest` (`fail-fast: false`, 30 minutes), Python 3.11, with
`astral-sh/setup-uv@v6` and its cache. Its triggers are a `pull_request`, a `push` to `develop` or `master`, and a
`workflow_dispatch`, and each of the first two runs only when a change touches `packaging/**`, `src/**`,
`tests/packaging/**`, `pyproject.toml`, `uv.lock` or the workflow itself. Its steps, in order, any of which fails the job:

1. `uv sync --locked --group freeze --no-editable` (install).
2. `uv run --no-sync python packaging/freeze/freeze_setup.py` (freeze, id `freeze`).
3. `uv run --no-sync python packaging/freeze/bundled_licences.py` (licences).
4. `uv run --no-sync python packaging/freeze/build_archive.py` (archive, id `archive`).
5. `uv run --no-sync pytest tests/packaging/freeze` with `HSCAFFOLD_FROZEN_BUILD=build/freeze` and
   `HSCAFFOLD_FROZEN_ARCHIVE=build/archive`, which tests the build and the archive.
6. `actions/upload-artifact@v4` of `build/archive` as `hscaffold-<runner.os>-<runner.arch>`, when the archive step
   succeeded, with `if-no-files-found: error` and `retention-days: 7`.

It differs from the `freeze` job of `ci.yml`, which stays: `freeze` runs over the systems of the scope (Linux only on a
pull request, all three on a full run), uploads `build/freeze` only for a release, a hotfix, a push to `master` or a run
by hand, and tests the build alone. `binary` always runs on all three systems, adds the licences, packs the archive
with `build_archive.py`, tests the archive too, and uploads `build/archive` on every run. It signs and releases nothing: attaching the archives to a release is
T9.07.

### 9. `automerge.yml`, job `merge`

Runs when the finished workflow's conclusion is `success`, on `ubuntu-slim`, 10 minutes. Job permissions: `contents`,
`pull-requests` and `issues` write, `checks` and `statuses` read. Secrets: `GITHUB_TOKEN` (as `GH_TOKEN`) and
`RELEASE_TOKEN`. The checkout is pinned to a commit hash with `persist-credentials: false`. Its single step, in order:

1. Finds the open, non-draft pull request of the head branch, labelled `automerge`, to `develop` or `master`, whose head
   is the commit that ran. None: it prints why and exits 0.
2. Reads the check runs (except its own `merge`) and the commit statuses of that commit, keeps the latest of each by id,
   and waits (exit 0) while any is not `success`, `skipped` or `neutral`. A later workflow completion retries.
3. For `master`: refuses a head that is not `release/*` or `hotfix/*`. Without `RELEASE_TOKEN`, or without an `x.y.z`
   at the start of the branch name, it labels the pull request `needs-person`, comments, and stops. Otherwise it merges
   with a merge commit and `--match-head-commit`, reads `docs/releases/v<version>/RELEASE_NOTES.md` from the merge
   (a one-line fallback if missing), creates the release `v<version>`, recreates the head branch if GitHub deleted it,
   and opens a pull request back to `develop` labelled `automerge`.
4. For `develop`: a `release/*` or `hotfix/*` head with `RELEASE_TOKEN` merges with it. Any other pull request, or a
   release without the secret, that touches `.github/workflows/` gets `needs-person`. Otherwise it merges with a merge commit titled
   `<title before the first colon>: merge <branch> into develop (#<n>)`.
5. Runs `.github/scripts/releases/close_done.py --repo <repo> --pr <n>` to close the issues, epics, phases and
   milestones the merge finished.
6. Deletes the head branch through the API, unless it is `develop`, `master` or `main`, it moved since, or another open
   pull request uses it (TKT-25).

> [!WARNING]
> The `merge` step is the only one that can leave a pull request half done: a failure after the merge to `master` (the
> release notes read, the release creation, the way back) does not undo the merge, and the next run of this workflow
> exits on step 1.

## 🕸️ Code graph

![graphify graph of .github/workflows](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the files of this folder. Its logic is the steps above, and the code the jobs run is drawn in the graphs of [`packaging/`](../../packaging/README.md) and of `src/hscaffold/`.

| Secret or variable | Used by | For |
| --- | --- | --- |
| `GITHUB_TOKEN` | `automerge.yml` | Merging into `develop`, labels and comments |
| `RELEASE_TOKEN` | `automerge.yml` | Merging a release into `master`, the GitHub release, the way back. May carry changes to CI |
| `HSCAFFOLD_FROZEN_BUILD` | `freeze` | The folder the frozen-binary tests read (`build/freeze`) |
| `HSCAFFOLD_NODE_PROJECTS`, `HSCAFFOLD_REAL_KEYRING` | `typescript-pack`, `keyring` | Switch on the tests that need Node or a real keyring |

## 📁 Structure

```text
.github/workflows/
├── README.md        # This page
├── ci.yml           # scope, checks, harness, freeze, typescript-pack and keyring jobs
├── automerge.yml    # Merges a labelled pull request once its checks pass, and a release into master
├── gitflow.yml      # Checks the branch, base and title of a pull request
└── package-binaries.yml # Freezes, licenses, archives and tests the engine on three systems, then uploads the archive
```

## 🚀 Usage

The workflows run by themselves on each pull request and push. A maintainer starts a full run by hand from the Actions tab (`workflow_dispatch`), or by labelling a pull request `full-matrix`. To run the freeze locally, as the `freeze` job does,
see the usage of [`packaging/`](../../packaging/README.md).

## ✅ Testing

A workflow is tested by the pull request that changes it, and by `tests/ci/workflows/`
(`uv run pytest tests/ci/workflows -n 2`, which runs `scope` and `rules` under bash against throwaway Git
repositories and reads the YAML for time limits, runners and permissions). The freeze is tested with:

```bash
HSCAFFOLD_FROZEN_BUILD=build/freeze uv run --no-sync pytest tests/packaging/freeze
```

## 📖 Related documentation

- [T10, distribution](../../docs/specs/03-technical/t10-distribution/README.md), and
  [REQ-T10-01](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md).
- [D17, install channels](../../docs/specs/06-decisions/distribution/d17-install-channels.md).
- [NFR-PLAT-02 and NFR-PLAT-09, platforms](../../docs/specs/05-non-functional/platforms.md) and
  [NFR-PERF-01, performance](../../docs/specs/05-non-functional/performance.md).
- [REQ-T02-02, the Python pack with uv, Ruff, mypy and pytest](../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md)
  and [REQ-T02-05, the variants of a pack for other tools](../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md),
  which the Poetry step serves.
- [`packaging/`](../../packaging/README.md), the freeze set-up that the `freeze` job runs.
- [REQ-T02-03, the TypeScript pack with pnpm, Vite, ESLint, Prettier, Vitest and Playwright](../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md),
  whose CI job is `typescript-pack`.

**Proposed for P9, not built here:** the release pipeline (the release workflow, its publication of the binaries and
the install channels), and the timing targets of [NFR-PERF-01](../../docs/specs/05-non-functional/performance.md).

<p align="center"><sub>Part of <a href="../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
