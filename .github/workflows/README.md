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
  <b>The workflows</b> run the <b>checks</b> of <b>Harness-Scaffold</b> on every pull request and every push to
  <code>develop</code> and <code>master</code>, on Windows, macOS and Linux, and freeze the <b>binaries</b> that the
  install channels ship, and run the real keyring round trip of the credentials on each system. Nothing here runs the
  engine for a user.
</p>

> [!NOTE]
> **Status:** `ci.yml` (T0.03) runs the checks and the `freeze` job (T0.10) builds the frozen binaries on three
> runners, and its `typescript-pack` job (T2.03) runs the generated TypeScript projects on the systems the scope gives it. `automerge.yml` and `gitflow.yml` keep the GitFlow branches in order (TKT-15). The release pipeline is
> **Proposed** for P9 and not written yet.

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

This folder holds the GitHub Actions workflows of the repository: the CI, the GitFlow checks and the automatic merge of
pull requests. The maintainers read it, and every pull request runs through it. It sits in `.github/` beside the CI
scripts, in the layout of [D438](../../docs/specs/06-decisions/technical/d438-repository-layout.md) (see the
[repository layout](../../docs/specs/03-technical/repository-layout.md)).

| Delivers | Specification |
| --- | --- |
| Frozen binaries for every platform, built in CI | [REQ-T10-01](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) |
| The install channels the binaries are shipped through | [D17](../../docs/specs/06-decisions/distribution/d17-install-channels.md) |
| The whole distribution technical capability | [T10](../../docs/specs/03-technical/t10-distribution/README.md) |
| Credentials kept in the operating system's keyring | [REQ-T08-01](../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md) |
| The keyring, with environment variables as the override | [D19](../../docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md) |

## 💼 Business logic

- **Every change is checked on three systems.** The engine must work on Windows, macOS and Linux, so `ci.yml` runs the
  checks on all three, on the lowest Python the project supports
  ([NFR-PLAT-02](../../docs/specs/05-non-functional/platforms.md)), and a red job blocks the merge
  ([NFR-PLAT-09](../../docs/specs/05-non-functional/platforms.md)).
- **The Python pack is tested with Poetry present.** The tests of the Python pack run the five commands of the `poetry`
  toolchain in CI, so the `checks` job installs Poetry with `pipx` on each system, and the tests fail there when Poetry
  is missing ([REQ-T02-02](../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md),
  [REQ-T02-05](../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md)).
- **The TypeScript pack is run where it ships.** The generated TypeScript projects (pnpm, Vite, Vitest, Playwright) are
  built and tested by the `typescript-pack` job, which follows the scope like the other engine jobs: on Linux for a
  pull request, and on Windows, macOS and Linux at night, at a release and on a `full-matrix` run, with Node 22 and
  pnpm 10, so that a project that installs on one system is shown to install on the others
  ([NFR-PLAT-09](../../docs/specs/05-non-functional/platforms.md),
  [REQ-T02-03](../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md)).
- **The binaries are built where they run.** The `freeze` job builds the frozen programs on each operating system, so
  that a binary is never cross-compiled
  ([REQ-T10-01](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)).
- **Each binary is kept as an artefact.** Every build is uploaded, so that a person can test or ship the exact build a
  check ran on ([D17](../../docs/specs/06-decisions/distribution/d17-install-channels.md)).
- **The keyring is tested for real.** The `keyring` job runs the save, read and delete round trip through the store on
  each system the scope gives, against the operating system's own keyring: Keychain on macOS, Credential Manager on
  Windows and a Secret Service on Linux. Each system runs its own independent round trip, so that a token stored on each
  system is read back and removed on that same system ([REQ-T08-01](../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md),
  [D19](../../docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md),
  [NFR-PLAT-09](../../docs/specs/05-non-functional/platforms.md)).
- **A person merges a change to the workflows.** GitHub never lets the automatic token change `.github/workflows/`, so
  a change to CI is merged by a maintainer, not by `automerge.yml` (TKT-15).

## ⚙️ How it works

```mermaid
flowchart LR
    pr[Pull request or push] --> ci[ci.yml]
    ci --> checks[checks: ruff, format, mypy, Poetry, pytest]
    ci --> harness[harness: tests of the bootstrap harness]
    ci --> freeze[freeze: cx_Freeze build]
    ci --> tspack[typescript-pack: pnpm, Vite, Vitest, Playwright]
    ci --> keyring[keyring: round trip through the real keyring]
    freeze --> artefact[(Artefact hscaffold-os-arch)]
```

1. **`checks`.** On Windows, macOS and Linux with Python 3.11, and on Linux with Python 3.14, the job runs `ruff check`,
   `ruff format --check` and `mypy`, then installs Poetry with `pipx install poetry`, then runs `pytest`
   ([`ci.yml`](ci.yml)). The Poetry step lets the tests of the Python pack run the `poetry` toolchain, and it fails the
   job when Poetry is missing.
2. **`harness`.** The tests of the bootstrap harness run in a job of their own, on Linux with Python 3.13, since the
   harness is written for that version ([`ci.yml`](ci.yml)).
3. **`typescript-pack`.** The job waits for `scope`, runs only when the scope says the code changed, and takes its
   systems from it: Linux on a pull request, `ubuntu-latest`, `macos-latest` and `windows-latest` at night, at a
   release and on a `full-matrix` run, with `fail-fast: false`. It sets up uv with Python 3.11, pnpm 10 and Node 22, then runs `uv sync --locked`. On Linux only, it installs the
   Chromium system libraries with `npx --yes playwright@1.65.2 install-deps chromium`. It then runs
   `pytest tests/extension/pack/typescript -n 2` on the other tests, then the generated projects in one process
   (`-p no:xdist`), because each project's e2e server holds port 4173, with `HSCAFFOLD_NODE_PROJECTS=1`
   ([`ci.yml`](ci.yml)). The `checks` job does not
   run these command runs: the generated-project test skips them unless that variable is set to `1`, so the `checks` job
   keeps its time for the engine's own checks.
4. **`freeze`.** The job runs on three runners, `ubuntu-latest`, `macos-latest` and `windows-latest`, with
   `fail-fast: false`, so that one system failing does not stop the others. It installs the `freeze` group with
   `uv sync --locked --group freeze --no-editable`, then runs [`freeze_setup.py`](../../packaging/freeze/freeze_setup.py)
   with `uv run --no-sync`, then runs `pytest tests/packaging/freeze` with `HSCAFFOLD_FROZEN_BUILD=build/freeze`
   ([`ci.yml`](ci.yml)).
5. **The artefact.** The build folder `build/freeze` is uploaded as `hscaffold-<os>-<arch>`
   (`${{ runner.os }}` and `${{ runner.arch }}`). The upload runs even when the tests fail, but only once the freeze
   itself has succeeded, and it fails when no file is found ([`ci.yml`](ci.yml)).
6. **`keyring`.** The job waits for `scope`, runs only when the scope says the code changed, and takes its systems from
   it, as the `typescript-pack` job does. It sets `HSCAFFOLD_REAL_KEYRING=1`, installs the locked environment with
   `uv sync --locked`, and runs `pytest tests/core/credential/real/keyring -p no:xdist`. On Linux only, it installs
   `gnome-keyring` and `dbus-x11`, then runs the tests inside `dbus-run-session`, where `gnome-keyring-daemon` is
   unlocked to give an open Secret Service ([`ci.yml`](ci.yml)). The `checks` job skips that test, so the real keyring
   is used only here.
7. **Merging.** `automerge.yml` merges a pull request into `develop` once its checks pass, and never a change to
   `.github/workflows/`, which a person merges ([`automerge.yml`](automerge.yml)).

**The `freeze` job at a glance:**

| Part | Value |
| --- | --- |
| Runners | `ubuntu-latest`, `macos-latest`, `windows-latest` |
| Python | 3.11, set through `astral-sh/setup-uv` |
| Steps | Install, Freeze, Binary (tests on the build), Upload |
| Artefact | `hscaffold-${{ runner.os }}-${{ runner.arch }}`, the folder `build/freeze` |
| Timeout | 30 minutes per runner |

## 🕸️ Code graph

![graphify graph of .github/workflows](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the files of this folder. Its logic is the steps above, and the code the jobs run is drawn in the graphs of [`packaging/`](../../packaging/README.md) and of `src/hscaffold/`.

## 📁 Structure

```text
.github/workflows/
├── README.md        # This page
├── ci.yml           # The checks on three systems, the harness tests, the freeze job, the TypeScript pack job and the keyring job
├── automerge.yml    # Merges a pull request once its checks pass, GitFlow (TKT-15)
└── gitflow.yml      # Checks the GitFlow branches of a pull request
```

## 🚀 Usage

The workflows run by themselves on each pull request and push. To run the freeze locally, as the `freeze` job does,
see the usage of [`packaging/`](../../packaging/README.md).

## ✅ Testing

A workflow is tested by the pull request that changes it: its jobs run on the pull request, and a failing step fails
the check. The freeze is tested with:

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
