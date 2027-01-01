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
> **Status:** nine workflows exist. `ci.yml` (T0.03), `gitflow.yml` and `automerge.yml` (TKT-15) check and merge the
> pull requests. The packaging workflows build and check the install channels: `package-binaries.yml` (T9.01),
> `package-pypi.yml` (T9.02), `package-homebrew.yml` (T9.03), `package-winget-scoop.yml` (T9.04) and
> `package-checksums.yml` (T9.06). `release.yml` (T9.07) calls them on a version tag and publishes the release to every
> channel. The binaries are **unsigned** while [Q4](../../docs/specs/07-questions/q4-code-signing-of-the-binaries.md) is
> open.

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

This folder holds the nine GitHub Actions workflows of the repository. Maintainers read it, and every pull request runs
through it. It sits in `.github/` beside `scripts/` (`bootstrap_ci/`, and `releases/close_done.py` that `automerge.yml`
calls), in the [repository layout](../../docs/specs/03-technical/repository-layout.md). Its tests are `tests/ci/workflows/`, which run
the `scope` and `rules` scripts under bash, and `tests/packaging/freeze/` and `tests/core/credential/real/keyring/`,
which the jobs run for real.

| Workflow | Name | Runs on | Jobs |
| --- | --- | --- | --- |
| [`release.yml`](release.yml) | `release` | `push` of a tag `v*`, `workflow_dispatch` with the boolean input `dry-run` (default `true`) | `plan`, `binaries`, `pypi`, `homebrew`, `winget-scoop`, `checksums`, `verify`, `manifests`, `publish-pypi`, `publish-release`, `publish-tap`, `publish-winget`, `publish-scoop`, `summary` |
| [`ci.yml`](ci.yml) | `CI` | `pull_request`, `push` to `develop` and `master`, `schedule` (`17 3 * * *`, UTC), `workflow_dispatch` | `scope`, `checks`, `harness`, `freeze`, `typescript-pack`, `keyring` |
| [`package-pypi.yml`](package-pypi.yml) | `package-pypi` | `workflow_dispatch` and `workflow_call`, both with the boolean input `publish` (default `false`) and the string input `version` (the tag's when empty) | `build`, `install`, `test-index`, `test-install`, `pypi` |
| [`gitflow.yml`](gitflow.yml) | `gitflow` | `pull_request` of type `opened`, `edited`, `reopened`, `synchronize` | `rules` |
| [`automerge.yml`](automerge.yml) | `automerge` | `workflow_run` of `CI` or `gitflow`, type `completed` | `merge` |
| [`package-binaries.yml`](package-binaries.yml) | `Package binaries` | `pull_request` and `push` to `develop` and `master` touching `packaging/`, `src/`, `tests/packaging/`, `pyproject.toml`, `uv.lock` or the workflow, `workflow_dispatch` and `workflow_call` | `scope`, `binary` |
| [`package-homebrew.yml`](package-homebrew.yml) | `Package Homebrew` | `pull_request` and `push` to `develop` and `master` touching `packaging/`, `src/`, `tests/packaging/`, `pyproject.toml`, `uv.lock` or the workflow, `workflow_dispatch` and `workflow_call` | `scope`, `formula` |
| [`package-checksums.yml`](package-checksums.yml) | `package-checksums` | `workflow_call` and `workflow_dispatch`, both with the string input `run-id` (the run whose artefacts are summed, this run when empty) | `checksums`, `verify` |
| [`package-winget-scoop.yml`](package-winget-scoop.yml) | `Package winget and Scoop` | `push` to `develop` and `master` touching `packaging/freeze/`, `packaging/winget/`, `packaging/scoop/`, `src/hscaffold/model/core/packaging/`, `pyproject.toml`, `uv.lock` or the workflow, `workflow_dispatch` and `workflow_call` | `windows` |

| Delivers | Specification |
| --- | --- |
| Winget and Scoop manifests, validated and installed on Windows, a changed archive refused | [REQ-T10-04](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md) |
| The archive's SHA-256 in each manifest, checked at install so a changed archive is refused | [REQ-T10-06](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md) |
| Frozen binaries for every platform, built in CI | [REQ-T10-01](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) |
| The Homebrew tap formula, tested and audited in CI, published later | [REQ-T10-03](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md) |
| The PyPI package, built, checked, installed and published | [REQ-T10-02](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md) |
| A checksum of every artefact, the sums checked on three systems, and the signed provenance | [REQ-T10-06](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md) |
| No credential in any artefact or in the checksum file | [REQ-T08-03](../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) |
| The install channels the binaries and the package are shipped through | [D17](../../docs/specs/06-decisions/distribution/d17-install-channels.md) |
| Every command can run again and does nothing twice | [REQ-T01-03](../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md) |
| Packs and adapters found through a registry, third-party ones included | [REQ-T01-05](../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md) |
| One release pipeline for every channel: one tag builds, verifies and publishes each channel in a fixed order | [REQ-T10-07](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md) |
| The release's checksums, attested, and the sums checked on three systems before any channel publishes | [REQ-T10-06](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md) |
| The release's credentials read from the secret store only, never a configuration file or a log | [REQ-T08-03](../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) |
| Every release run can run again and publishes nothing twice | [REQ-T01-03](../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md) |
| The install channels the release is published through: PyPI, GitHub, Homebrew, winget and Scoop | [D17](../../docs/specs/06-decisions/distribution/d17-install-channels.md) |
| The minimum Python version for PyPI installs (open) | [Q1](../../docs/specs/07-questions/q1-minimum-python-version.md) |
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
  job on Linux and Windows whenever the packaging, the engine's code or its lock changes, and on macOS too for every
  push to `develop` or `master`, so a broken freeze shows before a release ([REQ-T10-01](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)).
- **The Homebrew formula is tested before it is published.** `package-homebrew.yml` builds the formula from the frozen
  archive on Linux and macOS, installs it from a throw-away local tap, runs `brew test` and `brew audit --strict`, and
  checks that a changed archive is refused ([REQ-T10-03](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md)).
  It publishes nothing and signs nothing; `release.yml` calls it and pushes the formula to the tap.
- **The Windows packages are checked on Windows only on a push, a run by hand or a release call.** `package-winget-scoop.yml` has no `pull_request` trigger, so it spends Windows minutes only on a push to `develop` or `master`, a run by hand, or a call from a release (D42). `automerge.yml` waits only for the workflows that check a pull request, so it does not wait for this one.
- **A pull request waits for a macOS runner only when it changes the packaging.** GitHub's hosted macOS runners are
  scarce, and a job that waits for one is often cancelled before it starts. The `scope` job of both packaging workflows
  leaves the macOS leg out of a pull request that changes neither `packaging/` nor one of the two workflows, unless it
  comes from a release or a hotfix, goes to `master` or is labelled `full-matrix`. A leg left out is no check at all, so
  `automerge.yml` never waits for it.
- **Only a release or a hotfix reaches `master`**, merged with the `RELEASE_TOKEN` secret (TKT-26).
- **The PyPI publication takes no token.** `test-index` and `pypi` run in the `testpypi` and `pypi` environments with
  `id-token: write`, so PyPI trusts the workflow by OIDC (trusted publishing) and no password is stored.
- **Nothing is published twice.** Each publishing job asks the index whether the version is already there
  (`packaging/pypi/index.py`) and skips the upload when it is, reporting it in the log.
- **Python 3.10 is refused.** The package needs Python 3.11 or later, so an install on 3.10 must fail, name `>=3.11`
  and leave nothing installed, with both `uv` and `pipx` ([Q1](../../docs/specs/07-questions/q1-minimum-python-version.md) is still open).
- **A third-party pack is found.** After the install, a sample pack in another folder must appear in the registry of
  the installed tool (REQ-T01-05).
- **Only a tag reaches PyPI.** The `pypi` job runs for a tag ref and `publish` only, after `test-index` and `test-install`.
- **Every artefact has a checksum, checked on three systems.** `checksums` writes `SHA256SUMS` for the archives, the
  wheel and the source package, and `verify` checks it with `sha256sum`, `shasum` and `verify.ps1`, then proves that a
  changed byte fails ([REQ-T10-06](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)).
- **No credential ships.** `checksums` refuses the release when a credential, token or private key is found, before the
  provenance is signed ([REQ-T08-03](../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- **Binaries stay unsigned until Q4 is decided.** No job signs a platform binary, so the programs are unsigned
  ([Q4](../../docs/specs/07-questions/q4-code-signing-of-the-binaries.md)).
- **One tag, or a dry run by hand, builds and verifies everything.** `release.yml` runs on a `v*` tag, or by hand with
  `dry-run` on by default. Either way it builds the archives, the wheel and the source package, verifies the release's
  own archives on Linux, macOS and Windows, and writes the Homebrew formula and the winget and Scoop manifests
  ([REQ-T10-07](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)).
- **Only a `v<x.y.z>` tag equal to the project version publishes.** `plan` refuses a tag that names another version,
  and a dry run, or a ref that is not a release tag, builds and verifies everything and publishes nothing (UC-F6-06).
- **The channels are published in a fixed order:** PyPI, the GitHub release, the Homebrew tap, winget, then Scoop. Each
  one waits for the one before it, so a channel never gets a release the earlier ones did not reach.
- **Nothing is published twice, and a half-published release is completed.** The PyPI job asks the index first, the
  GitHub release adds only the assets it lacks, and each push to a manifest repository commits only when a file changed.
  A run on the same tag therefore finishes what a failed run left.
- **Credentials come from the secret store only.** The tokens of the tap, winget and Scoop repositories are secrets,
  never written in a file or a log ([REQ-T08-03](../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- **The tap, winget and Scoop are published only when configured.** Each channel publishes only when its repository
  variable (`HSCAFFOLD_TAP_REPOSITORY`, `HSCAFFOLD_WINGET_REPOSITORY`, `HSCAFFOLD_SCOOP_REPOSITORY`) and its token secret
  are set. Otherwise the job reports `not-configured` and publishes nothing.
- **No platform signing while Q4 is open.** The release carries unsigned binaries, and no channel asks for a signature
  ([Q4](../../docs/specs/07-questions/q4-code-signing-of-the-binaries.md)).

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
    pypi_run[package-pypi dispatch or call] --> pbuild[build, wheel and sdist]
    pbuild --> pinstall[install, uv and pipx on three systems]
    pbuild -->|publish| ptest[test-index, testpypi]
    pinstall -->|publish| ptest
    ptest -->|tag| ppypi[pypi]
    freeze --> artefact[(hscaffold-os-arch, 7 days)]
    pbpr[Pull request or push touching the engine, or by hand] --> pbscope[package-binaries.yml scope]
    pbscope -->|systems| binary[package-binaries.yml binary]
    binary --> archive[(hscaffold-os-arch, 7 days)]
    wsp[Push to develop or master, by hand or a call] --> windows[package-winget-scoop.yml windows]
    windows --> wsarchive[archive, manifests, tampered copy]
    wsarchive --> wserve[local server 127.0.0.1:8765]
    wserve --> wsinstall[winget and Scoop, refused then real install]
    checks --> done{workflow_run completed, success}
    harness --> done
    rules --> done
    done --> merge[automerge.yml merge]
    merge -->|develop| dev[merge commit, close_done.py, delete branch]
    merge -->|master| rel[merge, tag, GitHub release, way back to develop]
    merge -->|changes workflows| person[label needs-person]
    pbhr[Pull request or push touching the engine, or by hand] --> phscope[package-homebrew.yml scope]
    phscope -->|systems| formula[package-homebrew.yml formula]
    formula --> tap[(throw-away local tap, never published)]
    release[release.yml, tag or dry run] --> rplan[plan, version and publish]
    rplan --> binaries_flow[package-binaries.yml]
    rplan --> pypi_flow[package-pypi.yml, no publish]
    rplan --> rhomebrew[package-homebrew.yml]
    rplan --> rwinget[package-winget-scoop.yml]
    binaries_flow --> checksums_flow[package-checksums.yml checksums]
    pypi_flow --> checksums_flow
    checksums_flow --> rverify[verify, three systems]
    checksums_flow --> manifests_flow[manifests, formula and winget and Scoop]
    rverify --> rpypi[PyPI]
    manifests_flow --> rpypi
    rpypi --> rrelease[GitHub release] --> rtap[Homebrew tap] --> rwin[winget] --> rscoop[Scoop]
    checksums_flow --> sums[sums.py, scan.py, provenance]
    sums --> verify_flow[verify on Linux, macOS and Windows]
    site_pr[Pull request touching the site, or a call] --> site_build[docs-site.yml build]
    site_build --> site_strict[strict MkDocs build, link check]
    site_strict --> site_artifact[(documentation-site, 7 days)]
    site_strict --> site_pages[Pages artifact, when asked]
    site_strict --> site_done[Documentation site]
    site_done --> done
    rplan --> rsite[docs-site.yml, site]
    rsite --> rtest[test-site, test repository]
    rsite --> rdeploy[publish-site, GitHub Pages]
    rrelease --> rdeploy
```

Every workflow sets `permissions: contents: read` at the top, and only the `merge` job of `automerge.yml` raises it, and
the `checksums` job of `package-checksums.yml`, which also needs `actions`, `id-token` and `attestations`. `ci.yml` has `concurrency` group `ci-<ref>` with
`cancel-in-progress: true`, so a new push cancels the run before it. `automerge.yml` has group
`automerge-<head branch>` with `cancel-in-progress: false`, so a merge in progress is never cut. The `binary` job of
`package-binaries.yml` and the `formula` job of `package-homebrew.yml` hold their macOS legs one at a time, by a
job-level `concurrency` (see [section 8](#8-package-binariesyml-jobs-scope-and-binary)).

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

Needs `scope`, runs when `code` is `true`, `fail-fast: false`, 45 minutes, above its slowest passing runs (L-169,
L-205). Its matrix crosses the systems and Pythons of `scope` with three shards of the tests, which run side by side:
one leg for each pair, named after both, since `automerge.yml` judges a check by its name and waits for every one.
`tests/ci/workflows/test_ci_shards.py` fails when a test of `tests/`, those of `harness/` and `ci/` apart, is in no
shard or in two, so a new test folder is added to one shard.

| Shard | Folders of `tests/` |
| --- | --- |
| `module` | `module`, `packaging`, `contract`, `convention`, `layout`, `telemetry` |
| `model` | `model`, `extension` |
| `engine` | `engine`, `core`, `e2e`, `command` |

Steps, in order, any of which fails the job: `uv sync --locked`; `uv run ruff check .`;
`uv run ruff format --check .`; `uv run mypy src tests --exclude "^tests/(harness|ci)/"`; `pipx install poetry`; `uv run playwright install --with-deps chromium`; `uv run pytest -n 2 <the shard's folders>`.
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

### 8. `package-binaries.yml`, jobs `scope` and `binary`

`scope` (named `Binary · scope`, apart from the `Scope` of `ci.yml`, since `automerge.yml` judges each check by its
name) runs on `ubuntu-slim`, 5 minutes. It checks out two commits, a pull request's merge commit and its base, and
writes `systems`, the list of `SYSTEMS` (`["ubuntu-latest", "windows-latest", "macos-latest"]`) the legs run on. A push
and a run by hand get the whole list. A pull request loses `macos-latest` unless `git diff --name-only HEAD^1 HEAD`
names a file under `packaging/`, `package-binaries.yml` or `package-homebrew.yml`, its head is `release/*` or
`hotfix/*`, its base is `master`, or it is labelled `full-matrix`.

A pull request whose head is neither `release/*` nor `hotfix/*` and whose base is not `master` runs its macOS leg on
`INTEL` (`macos-15-intel`) instead of `macos-latest`: GitHub's arm64 macOS pool is the scarce one, and its jobs were
cancelled unstarted ("not acquired by Runner of type hosted"). A release, a hotfix, a pull request to `master`, a push
and a run by hand keep `macos-latest`, which builds the arm64 binary that is shipped.

GitHub gives the repository one macOS runner at a time, so the macOS legs of `binary` and of the `formula` job of
`package-homebrew.yml` run one after the other. Both jobs have the same job-level `concurrency`: a macOS leg, on
`macos-15-intel` or `macos-latest`, takes the group `macos-packaging-<head ref or ref>-<pull request head commit or
commit>`, shared by the two workflows, with `cancel-in-progress: false`. The second leg waits in GitHub's concurrency
queue, which has no time limit, rather than in the runner queue, which cancelled it unstarted after 15 minutes ("not
acquired by Runner of type hosted"). The commit is in the group because a group holds one pending job, which a newer
one replaces: keyed on the ref alone, the legs of a later push would cancel each other. Every other leg takes a group of
its own, `package-binaries-<run id>-<system>` or `package-homebrew-<run id>-<system>`, and is never held, even when
`release.yml` calls both workflows in one run. Neither workflow has a workflow-level `concurrency`.

`binary` waits for `scope` and runs on each of its `systems` (`fail-fast: false`, 30 minutes), Python 3.11, with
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
by hand, and tests the build alone. `binary` runs on all three systems but for a pull request that leaves the
packaging alone, adds the licences, packs the archive
with `build_archive.py`, tests the archive too, and uploads `build/archive` on every run. It signs and releases nothing:
`release.yml` attaches the archives to the release, through `workflow_call`.

### 8b. `package-homebrew.yml`, jobs `scope` and `formula`

`scope` (named `Homebrew · scope`) is the `scope` of `package-binaries.yml`, word for word, with `SYSTEMS`
`["ubuntu-latest", "macos-latest"]`: a pull request that changes neither `packaging/` nor one of the two workflows
runs the formula on Linux only. Its macOS leg shares the `concurrency` group of the macOS leg of `binary` (see
[section 8](#8-package-binariesyml-jobs-scope-and-binary)), so the two never wait for the one macOS runner at once.

`formula` waits for `scope` and runs on each of its `systems` (`fail-fast: false`, 45 minutes), Python 3.11, with
`astral-sh/setup-uv@v6` and its cache. Its triggers are the same as `package-binaries.yml`: a `pull_request`, a `push` to
`develop` or `master` and a `workflow_dispatch`, the first two only when a change touches `packaging/**`, `src/**`,
`tests/packaging/**`, `pyproject.toml`, `uv.lock` or the workflow itself. On Linux, the step `Homebrew path` adds
`/home/linuxbrew/.linuxbrew/bin` to the `PATH` of the later steps. Its steps, in order, any of which fails the job:

1. `uv sync --locked --group freeze --no-editable` (install).
2. `uv run --no-sync python packaging/freeze/freeze_setup.py` (freeze, id `freeze`).
3. `uv run --no-sync python packaging/freeze/bundled_licences.py` (licences).
4. `uv run --no-sync python packaging/freeze/build_archive.py` (archive, id `archive`).
5. `uv run --no-sync pytest tests/packaging/homebrew`, which writes the formula into the throw-away tap, installs it,
   runs `brew test` and `brew audit --strict`, and checks that a changed archive is refused.

It is also called by `release.yml` (`workflow_call`), which runs its `formula` job for the release.
It differs from `binary` in that it runs on two systems, not three, and in its last step, which tests the formula
rather than the archive alone. It uploads nothing and publishes nothing.

### 9. `automerge.yml`, job `merge`

Runs when the finished workflow's conclusion is `success`, for the workflows `CI`, `gitflow`, `Package binaries`,
`Package Homebrew` and `Documentation site` (T9.10), on `ubuntu-slim`, 10 minutes. Job permissions: `contents`,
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

### 13. `package-checksums.yml`, job `checksums`

Runs on `ubuntu-latest`, 15 minutes, with the job permissions `contents: read`, `actions: read`, `id-token: write` and
`attestations: write`, the only ones of the workflow beyond `contents: read`. It is run by `release.yml` or by
hand, and runs one at a time per ref (`concurrency` group `package-checksums-<ref>`, `cancel-in-progress: false`). Its
steps, in order, any of which fails the job:

1. `actions/checkout@v5` and `astral-sh/setup-uv@v6` with Python 3.11 and the cache.
2. `actions/download-artifact@v4` of the `hscaffold-*` artefacts into `release/`, merged, from the run given by
   `run-id` or from this run.
3. `actions/download-artifact@v4` of `pypi-dist` (the wheel and the source package) into `release/`, from the same run.
4. `uv run --no-project python packaging/checksums/sums.py` with `HSCAFFOLD_RELEASE_FOLDER=release`, which writes
   `release/SHA256SUMS`.
5. `uv run --no-project python packaging/checksums/scan.py` with the same folder, which refuses a credential.
6. `actions/attest-build-provenance@v2` of `release/SHA256SUMS` as the subject checksums.
7. `actions/upload-artifact@v4` of `release` as `release-checksums`, with `if-no-files-found: error` and
   `retention-days: 7`.

### 14. `package-checksums.yml`, job `verify`

Needs `checksums`, runs on `ubuntu-latest`, `macos-latest` and `windows-latest` (`fail-fast: false`, 15 minutes), with
`contents: read` only. Each job checks out the repository, downloads `release-checksums` into `release/`, then runs:

- **Linux** (`sha256sum -c SHA256SUMS` in `release`), **macOS** (`shasum -a 256 -c SHA256SUMS`) or **Windows**
  (`packaging/checksums/verify.ps1 -Folder release`), whichever matches the runner.
- **Tampered** copies `release` to `tampered`, appends a byte to the first file of `SHA256SUMS`, and runs the same
  check on the copy. The step fails when that check passes, so the proof that a changed file fails is part of every run.

### 9. `package-pypi.yml`, job `build`

Runs on `ubuntu-latest`, 15 minutes, with the output `version`. When `release.yml` calls it, `version` is the planned
version, and it is checked against the wheel. It checks out the repository, sets up uv with Python
3.11 and the uv cache, then: `uv build --out-dir dist` (the wheel and the source package); `uvx twine check --strict
dist/*`; and the step `metadata` (id `metadata`), which runs `uv run --locked --no-dev python packaging/pypi/metadata.py` with `HSCAFFOLD_DIST=dist` and
`HSCAFFOLD_RELEASE_TAG`, set to the ref name only on a tag, and writes the version. The `dist` folder is uploaded as the
artefact `pypi-dist`, with `if-no-files-found: error` and `retention-days: 7`.

### 10. `package-pypi.yml`, job `install`

Needs `build`, on `ubuntu-latest`, `macos-latest` and `windows-latest`, each with `uv` and `pipx` as the installer:
a matrix of six, `fail-fast: false`, 20 minutes, and `shell: bash` on every system. Each job downloads `pypi-dist`
and runs these steps:

- **Refusal.** It installs Python 3.10 with `uv python install 3.10`, then tries to install the first wheel of `dist/`
  on 3.10, with `uv tool install --python 3.10` or `pipx install --python`, logging to `refusal.log`. The step fails when
  the install succeeds, when the log does not name `>=3.11`, or when `harness-scaffold` is in `uv tool list` or
  `pipx list --short` afterwards.
- **Sample pack.** `packaging/pypi/sample.py` writes a throwaway pack to `build/sample-pack`, from the variable
  `HSCAFFOLD_SAMPLE_FOLDER`.
- **Install with uv** (`if: matrix.installer == 'uv'`) installs the wheel as a tool with `--with ./build/sample-pack`,
  adds the tool's bin folder to `GITHUB_PATH` and sets `HSCAFFOLD_TOOL_FOLDER`. **Install with pipx** does the same with
  `pipx install` and `pipx inject`, reading `PIPX_BIN_DIR` and `PIPX_LOCAL_VENVS`.
- **Version** prints `hscaffold --version` and `hscaffold --help`.
- **Registry** runs `uv run --locked --no-dev python packaging/pypi/environment.py` with `HSCAFFOLD_EXPECTED_PACK=throwaway`, so the sample pack must be
  found in the registry of the installed tool.

### 11. `package-pypi.yml`, job `test-index`

Runs when `publish` is set, after `build` and `install`, in the environment `testpypi`, 15 minutes, with
`contents: read` and `id-token: write`. Its `Exists` step runs `uv run --locked --no-dev python packaging/pypi/index.py` with
`HSCAFFOLD_PACKAGE_INDEX=https://test.pypi.org` and `HSCAFFOLD_RELEASE_VERSION` from `build`. When the version is not
there, `pypa/gh-action-pypi-publish@release/v1` uploads `dist` to `https://test.pypi.org/legacy/`, with no token. The
`Exists` step installs the project's locked runtime dependencies from PyPI, hash-checked by `uv.lock`, and nothing from the
test index: the job that holds `id-token: write` runs no code from the test index.

### 11b. `package-pypi.yml`, job `test-install`

Runs when `publish` is set, after `build` and `test-index`, 15 minutes, with `contents: read` only: no `id-token` and no
environment, so what it installs can never mint a token. Its last step fetches only `harness-scaffold==<version>` from
the test index with `uvx pip download --no-deps`, retrying six times at 20-second intervals because a new upload can take
a moment to show, then runs `uv tool install testindex/*.whl`, so that the dependencies come from PyPI alone and a
squatted name on the test index is never resolved (no `--index-strategy unsafe-best-match`). It runs `hscaffold --version`.

### 12. `package-pypi.yml`, job `pypi`

Runs when `publish` is set and the ref is a tag, after `build`, `test-index` and `test-install`, in the environment `pypi`, 15 minutes,
with the same permissions. Its `Exists` step runs `uv run --locked --no-dev python packaging/pypi/index.py` with `HSCAFFOLD_PACKAGE_INDEX=https://pypi.org`,
and `pypa/gh-action-pypi-publish@release/v1` uploads `dist` to PyPI when the version is not there yet.

The workflow runs one at a time per ref (`concurrency` group `package-pypi-<ref>`, `cancel-in-progress: false`), so a
publication in progress is never cut.

### 13. `package-winget-scoop.yml`, job `windows`

Runs on `windows-latest` (`timeout-minutes: 40`), with the `pwsh` shell by default, Python 3.11 through
`astral-sh/setup-uv@v6` with its cache. Its triggers are a `push` to `develop` or `master` touching the paths of the
winget, Scoop and freeze packaging, `pyproject.toml`, `uv.lock` or the workflow, a `workflow_dispatch` and a
`workflow_call`. Its steps, in order, any of which fails the job:

1. `uv sync --locked --group freeze --no-editable` (install), then the freeze and the licences, as `package-binaries.yml` does.
2. `uv run --no-sync python packaging/freeze/build_archive.py` (archive, id `archive`), which builds the Windows archive in `build/archive`.
3. The real manifests (id `manifests`): `uv run --no-sync python packaging/winget/manifest.py` and `uv run --no-sync python packaging/scoop/manifest.py` write the
   winget manifests to `build/winget` and the Scoop bucket to `build/scoop/bucket`, from the archive at
   `http://127.0.0.1:8765/archive`. The scripts import the packaging models of `hscaffold`, so they run in the environment
   that `uv sync --locked --group freeze` installed, with `--no-sync`.
4. The refused manifests (step `Tampered`): the first zip of `build/archive` is copied to `build/tampered`, its last byte is
   inverted, and both manifest scripts write their files to `build/refused`, pointing at
   `http://127.0.0.1:8765/tampered`.
5. The local server on `127.0.0.1:8765`, started hidden over `build`, which is polled for up to 30 seconds before the
   job goes on.
6. `winget settings --enable LocalManifestFiles`, after WinGet is installed from `Microsoft.WinGet.Client` when it is missing.
7. `winget validate --manifest build/winget`.
8. The refused winget install from `build/refused/winget`, which must fail: a success fails the job.
9. The real winget install from `build/winget`, then `hscaffold --version`, which must print `hscaffold` and the
   `VERSION` output of the manifests step.
10. Scoop set up with `get.scoop.sh`, its path added to `GITHUB_PATH`.
11. The refused Scoop install of `build/refused/scoop/bucket/hscaffold.json`, which must fail.
12. The real Scoop install of `build/scoop/bucket/hscaffold.json`, after an uninstall, then `hscaffold --version`, checked
    against the same `VERSION`.

It signs nothing and publishes nothing: `release.yml` attaches the archives to the release.

### 15. `release.yml`, jobs in order

Runs on a `push` of a tag `v*` and by `workflow_dispatch` with the boolean input `dry-run` (default `true`). Its
permissions are `contents: read` at the top. Its `concurrency` group is `release-<ref>` with `cancel-in-progress: false`,
so a release in progress is never cut. The jobs run in this order, and a job that fails stops those that need it.

1. **`plan`** (`Plan`, Ubuntu, 5 minutes). Runs `packaging/release/plan.py` with `HSCAFFOLD_DRY_RUN`. It writes the
   version, the tag `v<version>` and `publish`. Only a release tag `v<x.y.z>` equal to the project version publishes,
   and never a dry run.
2. **`binaries`**. Calls `package-binaries.yml`, which freezes and archives the engine on each system.
3. **`pypi`**. Calls `package-pypi.yml` with `publish: false` and the planned `version`, with `id-token: write`. It
   builds and checks the wheel and the source package, and installs them, and publishes nothing.
4. **`homebrew`** and **`winget-scoop`**. Call `package-homebrew.yml` and `package-winget-scoop.yml`, which prove the
   formula and the manifests before any channel is published.
5. **`checksums`**. Calls `package-checksums.yml` once `binaries` and `pypi` are done. It writes and attests
   `SHA256SUMS` for the archives, the wheel and the source package, and refuses a credential.
6. **`verify`** (Ubuntu, macOS and Windows, `fail-fast: false`, 20 minutes). Downloads `release-checksums` into a local
   folder served on `127.0.0.1:8766` as a GitHub release is laid out. It installs the release's own archives with
   `packaging/install/install.sh` or `install.ps1`, and checks that `hscaffold --version` prints `hscaffold <version>`.
7. **`manifests`** (Ubuntu, 10 minutes). Runs `uv run --locked --no-dev python` on `packaging/homebrew/formula.py`,
   `packaging/winget/manifest.py` and `packaging/scoop/manifest.py`, which write the Homebrew formula, the winget
   manifests and the Scoop manifest from the checksums and the release's download address, and uploads them as
   `release-manifests`.
8. **`publish-pypi`** (environment `pypi`, `id-token: write`, 15 minutes). Runs only when `publish` is `true`. It asks
   the index whether the version is there, uploads `dist` with trusted publishing when it is not, and reports
   `already-published` or `published`.
9. **`publish-release`** (`contents: write`, 15 minutes). Creates the GitHub release `v<version>` from
   `docs/releases/<tag>/RELEASE_NOTES.md` when there is none, and uploads each missing asset. `automerge.yml` may have
   created the release already, so it only adds what is missing.
10. **`publish-tap`**, then **`publish-winget`**, then **`publish-scoop`** (10 minutes each). Each runs
    `packaging/release/push.sh` with its repository variable and token secret, copies its manifests into the destination
    repository and pushes one commit only when a file changed. Without the variable or the secret, the job reports
    `not-configured`.
11. **`summary`** (`if: always()`, 5 minutes). Writes, whatever happened, the state of each channel and the failed jobs
    and steps, through `uv run --locked --no-dev python packaging/release/summary.py`.

Every `publish-*` job needs `plan` with `publish` `true`, so a dry run never reaches a channel. The `pypi` environment
is the only one a publishing job may enter, and PyPI's trusted publisher must name `release.yml` with the environment
`pypi`.

The documentation site (T9.10, REQ-T11-02, D18) has three jobs of its own:

- **`site`** calls `docs-site.yml` with the planned `version` and `pages` set when the run publishes. Every run builds
  and checks the site.
- **`publish-site`** (environment `github-pages`, `pages: write`, `id-token: write`, 10 minutes) runs after
  `publish-release` and only when `publish` is `true`. It deploys the Pages artifact of `site` with
  `actions/deploy-pages`, which replaces the site published before.
- **`test-site`** (10 minutes) runs only when the planned `site-target` is `test`, that is for a tag
  `v<version>-site-test.<n>` equal to the project version. It downloads the `documentation-site` artifact and pushes it
  alone, through `packaging/release/push.sh`, to the test repository, in its `docs/` folder. No channel is published.

The person's actions, which no workflow does: turn on GitHub Pages with **GitHub Actions** as its source, create the test
repository with Pages on its `docs/` folder, and push a site test tag to try it.

> [!NOTE]
> A pull request that touches only the site (`docs/**`, `mkdocs.yml`, `assets/**`, `packaging/site/**` or
> `docs-site.yml`) is checked by `docs-site.yml`, and `automerge.yml` waits for it before the merge.

### 16. `docs-site.yml`, job `build`

Runs on a pull request that changes `docs/**`, `mkdocs.yml`, `assets/**`, `packaging/site/**` or the workflow itself,
and by `workflow_call` from `release.yml` with the inputs `version` (empty for the development version) and `pages`.
Permissions: `contents: read`. It uses no secret (NFR-SEC-02). Its one job, `build`, runs on `ubuntu-latest` for 15
minutes, in this order:

1. Builds the site with `uv run --locked mkdocs build --strict --site-dir site`, the footer copyright read from
   `HSCAFFOLD_SITE_COPYRIGHT` (the version, or the development version). Strict mode fails on any warning.
2. Checks the internal links of the built site with `packaging/site/link.py` (`HSCAFFOLD_SITE_FOLDER=site`), run by
   path with `uv run --no-project python`. Its exit codes are in [`packaging/README.md`](../../packaging/README.md).
3. Uploads the `documentation-site` artifact, kept for 7 days, which the release's `test-site` job reuses.
4. When `pages` is set, uploads the same folder as the GitHub Pages artifact, which `publish-site` deploys.

### 17. `demo.yml`, job `render`

Runs on a pull request that changes the screencast (`packaging/demo/**`, `docs/manual/**`, `docs/demo/**`, the logo
files, `assets/demo/**`, `src/hscaffold/command/**`, its tests or the workflow itself), and by `workflow_call` and by
hand. Permissions: `contents: read`. It uses no secret (NFR-SEC-02). Its one job, `render`, runs on `ubuntu-24.04` for
30 minutes, in this order:

1. Installs the pinned tools of the run: VHS 0.10.0 and ttyd 1.7.7, and the static ffmpeg and ffprobe 7.0.2, each
   downloaded and checked against its SHA-256 digest, and the JetBrains Mono font 2.304. The tools are installed in
   `/usr/local/bin`, and the run checks the ffmpeg version it printed.
2. Installs the locked Python environment, and Playwright's Chromium.
3. Renders the screencast with [`render.sh`](../../packaging/demo/render.sh) into `build/demo`, without `--update`, so
   the committed files are not written. It fails when the text record differs from the committed one.
4. Checks the rendered folder with `uv run pytest tests/layout/documentation/demo -n 2`.
5. Uploads the MP4, the GIF, the poster and the text record as the `screencast` artifact, kept for 7 days, and fails
   when one is missing.

The film is described in [`packaging/demo/README.md`](../../packaging/demo/README.md).

## 🕸️ Code graph

![graphify graph of .github/workflows](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the files of this folder. Its logic is the steps above, and the code the jobs run is drawn in the graphs of [`packaging/`](../../packaging/README.md) and of `src/hscaffold/`.

| Secret or variable | Used by | For |
| --- | --- | --- |
| `GITHUB_TOKEN` | `automerge.yml` | Merging into `develop`, labels and comments |
| `RELEASE_TOKEN` | `automerge.yml` | Merging a release into `master`, the GitHub release, the way back. May carry changes to CI |
| `HSCAFFOLD_FROZEN_BUILD` | `freeze` | The folder the frozen-binary tests read (`build/freeze`) |
| `HSCAFFOLD_NODE_PROJECTS`, `HSCAFFOLD_REAL_KEYRING` | `typescript-pack`, `keyring` | Switch on the tests that need Node or a real keyring |
| Environment `testpypi` | `package-pypi.yml`, job `test-index` | Trusted publishing (OIDC, no token) to the test index |
| Environment `pypi` | `package-pypi.yml`, job `pypi` | Trusted publishing (OIDC, no token) to PyPI, for a tag only |
| `HSCAFFOLD_DIST`, `HSCAFFOLD_RELEASE_TAG` | `package-pypi.yml`, job `build` | The folder of the distribution and the tag, read by `metadata.py` |
| `HSCAFFOLD_PACKAGE_INDEX`, `HSCAFFOLD_RELEASE_VERSION` | `package-pypi.yml`, jobs `test-index` and `pypi` | The index that `index.py` asks, and the version it looks for |
| `HSCAFFOLD_SAMPLE_FOLDER`, `HSCAFFOLD_EXPECTED_PACK` | `package-pypi.yml`, job `install` | The folder of the sample pack, and the pack the registry must find |
| `HSCAFFOLD_TOOL_FOLDER` | `package-pypi.yml`, job `install` | The folder of the installed tool, set for the later steps |
| `HSCAFFOLD_FROZEN_ARCHIVE` | `package-homebrew.yml`, job `formula` | The archive folder the formula is written from (`build/archive`) |
| `HSCAFFOLD_BREW_TAP` | `package-homebrew.yml`, job `formula` | The name of the throw-away local tap (`hscaffold-test/local`), never published |
| `HOMEBREW_NO_AUTO_UPDATE`, `HOMEBREW_NO_ANALYTICS`, `HOMEBREW_NO_ENV_HINTS`, `HOMEBREW_NO_INSTALL_CLEANUP` | `package-homebrew.yml`, job `formula` | Set to `1` to keep Homebrew quiet, offline of updates and analytics, and to keep the runner's cache steady |
| `HSCAFFOLD_TAP_REPOSITORY`, `HSCAFFOLD_WINGET_REPOSITORY`, `HSCAFFOLD_SCOOP_REPOSITORY` | `release.yml`, jobs `publish-tap`, `publish-winget`, `publish-scoop` (repository variables) | The destination repository of each channel, as `owner/name`. Its channel is published only when it is set |
| `HSCAFFOLD_TAP_TOKEN`, `HSCAFFOLD_WINGET_TOKEN`, `HSCAFFOLD_SCOOP_TOKEN` | `release.yml`, jobs `publish-tap`, `publish-winget`, `publish-scoop` (secrets) | The token that writes to each destination repository, never printed. Its channel is published only when it is set |
| Environment `pypi` | `release.yml`, job `publish-pypi` | Trusted publishing (OIDC, no token) to PyPI, for a tag only |
| `HSCAFFOLD_PAGES_TEST_REPOSITORY` | `release.yml`, job `test-site` (repository variable) | The test repository of the site, as `owner/name`, with Pages on its `docs/` folder. Its site is pushed only when it is set |
| `HSCAFFOLD_PAGES_TEST_TOKEN` | `release.yml`, job `test-site` (secret) | The token that writes to the test repository, never printed |
| Environment `github-pages` | `release.yml`, job `publish-site` | The GitHub Pages deployment of the release site, with GitHub Actions as the Pages source |
| `HSCAFFOLD_DRY_RUN` | `release.yml`, job `plan` | `true` by default: the run builds and verifies, and publishes nothing |
| `HSCAFFOLD_ATTACHED` | `release.yml`, job `publish-release` | The file that lists the assets the release already holds |
| `HSCAFFOLD_NEEDS`, `HSCAFFOLD_RUN_JOBS` | `release.yml`, job `summary` | The results of the jobs, and the jobs and steps of the run, read by `summary.py` |
| `HSCAFFOLD_PUBLISH` | `release.yml`, job `summary` | Whether the run published, as planned by `plan` |
| `HSCAFFOLD_RELEASE_FOLDER` | `package-checksums.yml`, jobs `checksums` | The release folder that `sums.py` writes and `scan.py` searches (`release`) |
| `HSCAFFOLD_ARCHIVE_FOLDER` | `package-winget-scoop.yml`, job `windows` | The folder of the archive the manifests describe (`build/archive`) |
| `HSCAFFOLD_ARCHIVE_BASE_URL` | `package-winget-scoop.yml`, job `windows` | The address the local server gives the archive, real or tampered |
| `HSCAFFOLD_WINGET_FOLDER` | `package-winget-scoop.yml`, job `windows` | The folder of the winget manifests (`build/winget`) |
| `HSCAFFOLD_SCOOP_BUCKET` | `package-winget-scoop.yml`, job `windows` | The folder of the Scoop bucket (`build/scoop/bucket`) |
| `VERSION` | `package-winget-scoop.yml`, job `windows` | The version the install must report, read from the manifests step |

## 📁 Structure

```text
.github/workflows/
├── README.md        # This page
├── release.yml      # The release pipeline: builds, verifies and publishes every install channel, in order
├── ci.yml           # scope, checks, harness, freeze, typescript-pack and keyring jobs
├── package-pypi.yml # Builds, checks and installs the PyPI package, and publishes it when asked
├── package-checksums.yml # Writes and checks SHA256SUMS for a release, and attests its provenance
├── automerge.yml    # Merges a labelled pull request once its checks pass, and a release into master
├── gitflow.yml      # Checks the branch, base and title of a pull request
├── docs-site.yml    # Builds the documentation site in strict mode, checks its links, and keeps it as an artifact
├── package-binaries.yml # Freezes, licenses, archives and tests the engine on three systems, then uploads the archive
├── package-homebrew.yml # Freezes and archives the engine on Linux and macOS, then tests the Homebrew formula in a throw-away tap
├── package-winget-scoop.yml # Writes the winget and Scoop manifests, refuses a changed archive, and installs on Windows
└── demo.yml         # Renders the screencast from its script, checks it against the committed record, and uploads it
```

## 🚀 Usage

The workflows run by themselves on each pull request and push. A maintainer starts a full run by hand from the Actions tab (`workflow_dispatch`), or by labelling a pull request `full-matrix`.
To rehearse a release, start `release` by hand with `dry-run` on (the default): it builds and verifies every channel
and publishes nothing (`gh workflow run release.yml -f dry-run=true`). A release is made by pushing a tag
`v<x.y.z>` equal to the project version, and a re-run on the same tag finishes what a failed run left
(`gh workflow run release.yml -f dry-run=false` publishes only when its ref is that tag).
To build, check and install the package without publishing it, start `package-pypi` by hand with `publish` off. With
`publish` on, it uploads to the test index, and to PyPI too on a tag. To run the freeze locally, as the `freeze` job does,
see the usage of [`packaging/`](../../packaging/README.md).

## ✅ Testing

A workflow is tested by the pull request that changes it, and by `tests/ci/workflows/`
(`uv run pytest tests/ci/workflows -n 2`, which runs `scope` and `rules` under bash against throwaway Git
repositories, the `scope` of the two packaging workflows included (`test_package_workflows.py`), and reads the YAML for
time limits, runners and permissions). The PyPI workflow's structure is tested with
`uv run pytest tests/packaging/pypi/test_workflow.py`. The winget and Scoop workflow is tested with
`uv run pytest tests/packaging/winget/workflow`. The freeze is tested with:

```bash
HSCAFFOLD_FROZEN_BUILD=build/freeze uv run --no-sync pytest tests/packaging/freeze
```

The release pipeline is tested with `uv run pytest tests/packaging/release -n 2`, which runs `plan.py`, `push.sh`,
`summary.py` and `assets.py` against throw-away inputs.

The Homebrew formula is tested with `uv run --no-sync pytest tests/packaging/homebrew`, with `HSCAFFOLD_FROZEN_ARCHIVE` and
`HSCAFFOLD_BREW_TAP` set as in the workflow; its tests skip when those variables are missing.

## 📖 Related documentation

- [T10, distribution](../../docs/specs/03-technical/t10-distribution/README.md), and
  [REQ-T10-01](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md).
- [D17, install channels](../../docs/specs/06-decisions/distribution/d17-install-channels.md).
- [REQ-T10-03, the Homebrew tap](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md),
  whose Tests section `package-homebrew.yml` applies.
- [NFR-PLAT-02 and NFR-PLAT-09, platforms](../../docs/specs/05-non-functional/platforms.md) and
  [NFR-PERF-01, performance](../../docs/specs/05-non-functional/performance.md).
- [REQ-T02-02, the Python pack with uv, Ruff, mypy and pytest](../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md)
  and [REQ-T02-05, the variants of a pack for other tools](../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md),
  which the Poetry step serves.
- [`packaging/`](../../packaging/README.md), the freeze set-up that the `freeze` job runs.
- [REQ-T10-02, the PyPI package](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md),
  built and published by `package-pypi.yml`, and [D17, install channels](../../docs/specs/06-decisions/distribution/d17-install-channels.md).
- [REQ-T01-03, every command can run again and does nothing twice](../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
  and [REQ-T01-05, packs and adapters found through a registry](../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md),
  which the registry step checks.
- [REQ-T10-04, winget and Scoop](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md),
  built and installed by `package-winget-scoop.yml`, and [REQ-T10-06, checksums and signatures](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md).
- [Platforms, the systems the engine is checked on](../../docs/specs/05-non-functional/platforms.md).
- [Q1, minimum Python version for PyPI installs](../../docs/specs/07-questions/q1-minimum-python-version.md), still open.
- [REQ-T02-03, the TypeScript pack with pnpm, Vite, ESLint, Prettier, Vitest and Playwright](../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md),
  whose CI job is `typescript-pack`.

**Proposed for P9, not built here:** the timing targets of
[NFR-PERF-01](../../docs/specs/05-non-functional/performance.md). The test-index publication of `package-pypi.yml` is
also **Proposed**. Platform signing (Apple notarisation and Windows Authenticode) is **Proposed** too, and waits for
[Q4](../../docs/specs/07-questions/q4-code-signing-of-the-binaries.md).

- [REQ-T10-07, one release pipeline for every channel](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md),
  built by `release.yml`, and [UC-F6-06, release a version](../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md).
- [REQ-T08-03, no credential in a configuration file or a log](../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md),
  which the release's tokens follow, and [Q4, code signing of the binaries](../../docs/specs/07-questions/q4-code-signing-of-the-binaries.md), still open.

<p align="center"><sub>Part of <a href="../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
