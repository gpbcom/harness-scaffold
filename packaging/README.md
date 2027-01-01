<p align="center">
  <h1 align="center">📦 <code>packaging/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="cx_Freeze" src="https://img.shields.io/badge/freeze-cx__Freeze-0A9EDC">
  <img alt="PyPI" src="https://img.shields.io/badge/distribution-PyPI-3775A9?logo=pypi&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>Packaging</b> turns <b>Harness-Scaffold</b> into programs that run with <b>no Python installed</b>, on Windows,
  macOS and Linux. Its cx_Freeze set-up builds the frozen binaries, adds their licences and packs them into one
  archive per system, so that a user gets the same programs whichever way they install them.
</p>

> [!NOTE]
> **Status:** the frozen binaries, their bundled licences and their archive are built, and CI builds, tests and
> uploads them on Linux, Windows and macOS. The checksums, the credential scan and the signed provenance are built
> too, and `package-checksums.yml` runs them. The winget and Scoop manifests are generated and checked on a Windows
> runner. Their publication (the pipeline step, Scoop's `autoupdate` and the pull request to the winget community
> repository) is T9.07's. Platform signing (Apple notarisation and Windows Authenticode) is not
> built while [Q4](../docs/specs/07-questions/q4-code-signing-of-the-binaries.md) is open, so the binaries are
> **unsigned**: macOS and Windows may warn about them when they are opened
> ([REQ-T10-06](../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md),
> criterion 5). Attaching the archives to a release (T9.07), the other install channels and the timing targets stay
> **Proposed** for P9 and later, not built yet. The Homebrew tap is built here ([`homebrew/`](homebrew/README.md)),
> and publishing its formula on each release waits for T9.07.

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

This folder holds the packaging of the engine, the `hscaffold` command line. It is the place where the programs of the
distribution are frozen, one binary per operating system and architecture, with the licences of the libraries they
bundle, and packed into one archive per system, for the people who install the engine without a Python environment.
The operators and the maintainers of the release pipeline use it; the engine's users see only its output.

The folder sits beside `src/hscaffold/`, `tests/` and `docs/` in the layout of
the [repository layout](../docs/specs/03-technical/repository-layout.md). Its freeze set-up imports `hscaffold` as a
package and never changes it. Its entry scripts import the engine's command line and its registry, and nothing else.

| Delivers | Specification |
| --- | --- |
| Frozen binaries for every platform, built in CI | [REQ-T10-01](../docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) |
| The Homebrew tap, whose formula installs the frozen archives with a checksum check ([`homebrew/`](homebrew/README.md)) | [REQ-T10-03](../docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md) |
| The install channels the binaries are shipped through | [D17](../docs/specs/06-decisions/distribution/d17-install-channels.md) |
| A checksum of every artefact, a credential scan and the signed provenance of a release | [REQ-T10-06](../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md) |
| No credential in any artefact or in the checksum file | [REQ-T08-03](../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) |
| The licence of the engine, which the build copies beside the programs | [D8](../docs/specs/06-decisions/vision/d8-apache-2-licence.md) |
| Licences of the dependencies: no copyleft library in the build | [NFR-LIC-01 and NFR-LIC-02](../docs/specs/05-non-functional/licences-of-dependencies.md) |
| Packs and adapters found through a registry, third-party ones included, which the frozen build must list too | [REQ-T01-05](../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md) |
| Winget and Scoop manifests, generated from the release archive for Windows | [REQ-T10-04](../docs/specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md) |
| Checksums of the archive, which each manifest checks at install | [REQ-T10-06](../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md) |
| One release pipeline for every channel: the plan of the run, the assets of the release, the summary and the push of each channel ([`release/`](release/)) | [REQ-T10-07](../docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md) |
| Nothing is published twice: a second run for one tag publishes nothing | [REQ-T01-03](../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md) |
| The documentation site is published at each release, and a test tag can push it to a test repository first ([`site/`](site/)) | [REQ-T11-02](../docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md) and [D18](../docs/specs/06-decisions/distribution/d18-mkdocs-material-site.md) |
| The promotional screencast, rendered from a script into a GIF, a text record and an MP4 ([`demo/`](demo/README.md)) | [REQ-T11-09](../docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) |
| The whole distribution technical capability | [T10](../docs/specs/03-technical/t10-distribution/README.md) |

## 💼 Business logic

- **No Python needed.** A user who installs the engine from a binary does not have to install Python or manage an
  environment first ([REQ-T10-01](../docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)).
- **Install with the Python tools.** A user who already has `uv` or `pipx` installs the engine with
  `uv tool install harness-scaffold` or `pipx install harness-scaffold`, and gets the `hscaffold` command
  ([REQ-T10-02](../docs/specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md)).
- **Install with winget or Scoop on Windows.** A Windows user installs the same release archive with winget or Scoop,
  and gets the `hscaffold` command with no Python installed ([REQ-T10-04](../docs/specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md)).
- **A changed archive is refused.** Each manifest carries the SHA-256 of the archive, so an archive whose bytes differ
  from the released ones fails the check at install ([REQ-T10-06](../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)).
- **Python 3.10 is refused.** The package requires Python `>=3.11`, so an install on Python 3.10 fails, names the bound
  and installs nothing. The bound is proposed and still open ([Q1](../docs/specs/07-questions/q1-minimum-python-version.md)).
- **A third-party pack installed beside the tool is found.** A pack installed with the tool is listed by the registry of
  the installed environment, so the command finds it without a change to the engine
  ([REQ-T01-05](../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
- **The same programs everywhere.** One freeze set-up builds the same two programs on every operating system, so that
  a fix reaches every channel at once ([D17](../docs/specs/06-decisions/distribution/d17-install-channels.md)).
- **Licences travel with the programs.** The build carries the licence of the engine and the licence files of every
  library it bundles, so that the distribution meets its licence obligations
  ([D8](../docs/specs/06-decisions/vision/d8-apache-2-licence.md),
  [NFR-LIC-01 and NFR-LIC-02](../docs/specs/05-non-functional/licences-of-dependencies.md)).
- **No copyleft in the build.** A bundled library under a GPL, LGPL, AGPL or SSPL licence stops the build, so that the
  distribution never ships a licence it cannot carry
  ([NFR-LIC-01 and NFR-LIC-02](../docs/specs/05-non-functional/licences-of-dependencies.md)).
- **One archive per system.** Each system receives one archive named after the version, operating system and
  architecture, which is what the channels and the CI artefact hold.
- **The frozen build finds what the package finds.** The registry listing program lets CI check that a frozen build
  sees the same packs and adapters as the Python package, third-party ones included
  ([REQ-T01-05](../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
- **One line installs it on macOS and Linux.** A user with Homebrew installs the frozen program with
  `brew install gpbcom/tap/hscaffold`, and the formula refuses an archive whose SHA-256 sum has changed
  ([REQ-T10-03](../docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md),
  [REQ-T10-06](../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)).
- **Nothing is published twice.** A version that already exists on the index is skipped and reported, so a second run for
  one tag publishes nothing ([REQ-T01-03](../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- **Supported platforms.** The three operating systems and their architectures are those of
  [NFR-PLAT-02](../docs/specs/05-non-functional/platforms.md).
- **The licence travels with the package.** The wheel and the source package both carry the Apache-2.0 licence file
  ([D8](../docs/specs/06-decisions/vision/d8-apache-2-licence.md)).
- **Every artefact has a checksum.** A release holds one `SHA256SUMS` line per archive, wheel and source package, so
  that a person can check what they downloaded ([NFR-SEC-09](../docs/specs/05-non-functional/security.md),
  [REQ-T10-06](../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)).
- **A changed file fails the check on every system.** `sha256sum`, `shasum` and the `Get-FileHash` comparison of
  Windows each fail on a changed byte, and the workflow proves it by changing one on purpose
  ([REQ-T10-06](../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)).
- **No credential ships.** A release holding a private key, or a GitHub, GitLab, PyPI, AWS or API key, is refused before its checksums are signed,
  and the findings name the file and the kind only, never the text found
  ([REQ-T08-03](../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- **The pipeline signs the provenance.** The provenance of each artefact listed in `SHA256SUMS` is attested by GitHub's
  Sigstore-backed attestations, produced by the pipeline itself, with no secret of the project's own
  ([REQ-T10-06](../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)).

## ⚙️ How it works

### The PyPI package

```mermaid
flowchart LR
    build[uv build] --> dist[(dist/ wheel and sdist)]
    dist --> check[uvx twine check --strict]
    dist --> metadata[metadata.py]
    dist --> matrix[install matrix: uv and pipx, Windows, macOS, Linux]
    matrix --> refusal[Python 3.10 refused]
    matrix --> sample[sample.py writes a throw-away pack]
    sample --> install[wheel installed with the sample pack]
    install --> environment[environment.py finds the pack]
    environment --> index[index.py asks the index]
    index --> testpypi[test index]
    testpypi --> pypi[PyPI, on a tag only]
```

1. **The package is built.** `uv build --out-dir dist` writes the wheel and the source package of the `harness-scaffold`
   distribution ([`pyproject.toml`](../pyproject.toml)).
2. **The archives are checked.** `uvx twine check --strict dist/*` checks the long description and the metadata that
   PyPI reads, and [`metadata.py`](pypi/metadata.py) checks what the archives hold: the name, the licence, the
   `Requires-Python` bound, the `hscaffold` console script and its target, the `Project-URL` labels and the licence file
   in both archives. It reads the headers and the console scripts as `MetadataHeader` and `ConsoleScript` models.
3. **The install matrix runs.** The `package-pypi.yml` workflow of [`.github/workflows/`](../.github/workflows/package-pypi.yml)
   installs the wheel with `uv tool install` and with `pipx install` on Windows, macOS and Linux. On Python 3.10 the
   install must fail, and [`sample.py`](pypi/sample.py) writes a throw-away language pack, which the workflow installs
   beside the tool with `--with`, or with `pipx inject`.
4. **The environment is read.** [`environment.py`](pypi/environment.py) finds the interpreter of the tool's environment
   and runs the registry listing with it, as a `RegistryListing` built by `RegistryListingFactory`, to check that the
   sample pack is listed. Its standard output is read as JSON and its standard error is kept apart, so neither is
   mixed into the other. The listing is read as `KindListing` models
   ([REQ-T01-10](../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md),
   criterion 11).
5. **The index is asked.** [`index.py`](pypi/index.py) asks the JSON API of the index whether the version already exists,
   and writes the answer to the step summary and the workflow outputs. An existing version is skipped.
6. **The package is published.** The workflow uploads to the test index, then installs from it, and uploads to PyPI only
   when the ref is a tag. Publication uses trusted publishing (OIDC), with no token secret.

### Build, check and test the package

Build and check the package locally, from the repository root:

```bash
uv build --out-dir dist
uvx twine check --strict dist/*
uv run --locked --no-dev python packaging/pypi/metadata.py
```

Once the package is installed, the `hscaffold` command is on the path with `uv tool install` or `pipx install`. The
PyPI scripts are tested with `uv run pytest tests/packaging/pypi -n 2`.

### The frozen programs

```mermaid
flowchart LR
    sources[freeze/ sources and hscaffold package] --> setup[freeze_setup.py]
    setup --> cx[cx_Freeze build_exe]
    cx --> build[(build/freeze)]
    build --> licences[bundled_licences.py]
    licences --> build
    build --> archive[build_archive.py]
    archive --> packed[(build/archive)]
    build --> test[pytest tests/packaging/freeze]
    packed --> test
    packed --> upload[CI artefact hscaffold-os-arch]
```

1. **The dependencies are locked.** `uv sync --locked --group freeze --no-editable` installs the `freeze` group, with
   cx_Freeze, from the lock, and installs the package as a copy rather than an editable install, so that the frozen
   build holds the code that is tested ([`freeze_setup.py`](freeze/freeze_setup.py)).
2. **The set-up is run.** `FreezeSetup.freeze()` builds two executables with cx_Freeze: `hscaffold` from
   [`hscaffold_entry.py`](freeze/hscaffold_entry.py), and `hscaffold-registry-listing` from
   [`registry_listing_entry.py`](freeze/registry_listing_entry.py). It includes the whole `hscaffold` package, because
   the registry and Typer load modules by name, and the metadata of the distribution, so that `importlib.metadata`
   works in the frozen program ([`freeze_setup.py`](freeze/freeze_setup.py)).
   The frozen build also carries the grammar module of every tree language that a shipped pack declares through
   `tree_languages()` ([I-T02-01, the language pack interface](../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)).
   `FreezeSetup.frozen_packages()` finds them from `FreezeSetup.PACKS`, the shipped packs (Python and TypeScript today).
   The engine loads a grammar by its name, which the freezer cannot follow, so the `structure` rules run in the frozen
   build only because of this list ([Q15, the syntax tree engine of structural rules](../docs/specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md)).
3. **The metadata is found.** `FreezeSetup._metadata()` locates the `.dist-info` folder of the installed
   `harness-scaffold` distribution and adds it to the build under `lib/`. This is why the install must not be editable:
   an editable install has no copy of the package to freeze.
4. **The build is written.** cx_Freeze writes the programs and their libraries into `build/freeze/`, at the root of the
   repository.
5. **The licences are written.** `BundledLicences.write()` walks the runtime closure of the distribution, refuses the
   build when a bundled library is copyleft or has neither a licence file nor a declared licence, then copies `LICENSE`
   to the build and the licence files of each library to `licences/<name>/`. A library that ships no file gets a
   `NOTICE` file stating its name, version and licence instead ([`bundled_licences.py`](freeze/bundled_licences.py)).
6. **The archive is packed.** `BuildArchive.write()` names the archive `hscaffold-<version>-<os>-<arch>`, a `.zip` on
   Windows and a `.tar.gz` elsewhere, and packs every file of the build under one top folder of that name into
   `build/archive/`, replacing an archive of the same name ([`build_archive.py`](freeze/build_archive.py)).
7. **The build is tested without Python.** `pytest tests/packaging/freeze` runs with `HSCAFFOLD_FROZEN_BUILD` pointing
   to `build/freeze` and `HSCAFFOLD_FROZEN_ARCHIVE` pointing to `build/archive`, from a copy of the build and a `PATH`
   that holds no Python, so that the tests call the frozen programs and the archive alone.
8. **The build and the archive are uploaded.** The [`package-binaries.yml`](../.github/workflows/package-binaries.yml)
   workflow builds and tests on `ubuntu-latest`, `windows-latest` and `macos-latest`, and uploads `build/archive` as the
   artefact of each system, whether the tests pass or not, once the archive itself has been written. It signs and
   releases nothing.

### The Homebrew tap

The formula of each release is written from its `SHA256SUMS` by
[`homebrew/formula.py`](homebrew/formula.py), from its Ruby template. The formula lists the four frozen archives with
their checksums and installs the program with `write_exec_script`. The steps, the variables and the tests are in
[`homebrew/README.md`](homebrew/README.md).

### The checksums

```mermaid
flowchart LR
    download[download-artifact: hscaffold-* archives and pypi-dist] --> release[release/ folder]
    release --> sums[sums.py writes SHA256SUMS]
    sums --> scan[scan.py searches every file and archive member]
    scan --> provenance[attest-build-provenance signs SHA256SUMS]
    provenance --> upload[upload-artifact release-checksums]
    upload --> linux[Linux: sha256sum -c]
    upload --> macos[macOS: shasum -a 256 -c]
    upload --> windows[Windows: verify.ps1]
    linux --> tampered[changed copy must fail]
    macos --> tampered
    windows --> tampered
```

1. **The artefacts are gathered.** The `package-checksums.yml` workflow of [`.github/workflows/`](../.github/workflows/package-checksums.yml)
   downloads the `hscaffold-*` archives and the `pypi-dist` artefact of the run it is given, or of its own run, into
   `release/`.
2. **The sums are written.** [`sums.py`](checksums/sums.py) (`ChecksumFile.write()`) hashes every regular file at the top
   of `release/` with SHA-256, in name order, and writes `SHA256SUMS` in the `<digest>  <name>` form. It refuses a file
   of no known kind, and a release that lacks an archive, a wheel or a source package.
3. **The release is searched.** [`scan.py`](checksums/scan.py) (`SecretScan.findings()`) searches each file, and each
   member of every `.zip`, `.whl` and `.tar.gz`, for a private key, a GitHub, GitLab or PyPI token, an AWS key or an API
   key. A finding names its location and its kind, and the step fails, so nothing is signed with a secret inside.
4. **The provenance is signed.** `actions/attest-build-provenance` attests each artefact listed in `SHA256SUMS` as a subject, with its own digest, with
   the workflow's `id-token` and `attestations` permissions.
5. **The checksums are uploaded.** `release-checksums` holds the whole folder for seven days, for the verify jobs.
6. **Each system checks the sums.** The `verify` job runs on Ubuntu, macOS and Windows, checks `SHA256SUMS` with the
   tool of the system ([`verify.ps1`](checksums/verify.ps1) on Windows), then copies the folder, appends a byte to the
   first artefact, and expects the same check to fail. A check that passes on a changed file stops the job.

### The winget and Scoop manifests

```mermaid
flowchart LR
    archive[(build/archive hscaffold-version-windows-x86_64.zip)] --> winget[winget/manifest.py]
    archive --> scoop[scoop/manifest.py]
    winget --> wingetout[(build/winget three YAML files)]
    scoop --> bucket[(build/scoop/bucket hscaffold.json)]
    wingetout --> validate[validate with winget]
    bucket --> validate
    validate --> refused[refused copy: a changed archive fails the hash]
    validate --> install[winget or Scoop installs hscaffold]
```

1. **The scripts read the environment.** Both scripts import the packaging models of `hscaffold` and run by path with `uv run --locked --no-dev python`
   (the Windows workflow runs them with `uv run --no-sync python`, in the environment its freeze steps installed),
   and read the same
   variables: `HSCAFFOLD_ARCHIVE_FOLDER` is the folder of the archive (`build/archive` by default),
   `HSCAFFOLD_ARCHIVE_BASE_URL` the address of the folder that serves it, which must be set or the script stops,
   `HSCAFFOLD_RELEASE_VERSION` the version (read from the archive name when unset). `HSCAFFOLD_WINGET_FOLDER` gives the
   winget output folder (`build/winget`), and `HSCAFFOLD_SCOOP_BUCKET` the Scoop bucket folder (`build/scoop/bucket`)
   ([`winget/manifest.py`](winget/manifest.py), [`scoop/manifest.py`](scoop/manifest.py)).
2. **Winget writes three files.** [`WingetManifest`](winget/manifest.py) writes the files of `Gpbcom.HarnessScaffold`
   (Proposed identifier): the version file, the installer file, and the locale file for `en-US`. Each file is a
   `WingetFile` model. The installer is a
   `zip` (`InstallerType: zip`) whose nested portable program is `hscaffold.exe`, and it points to the archive by its
   address. It sets `ArchiveBinariesDependOnPath: true`, so that winget adds the install folder to the path instead of
   making a symlink: the frozen program needs its DLLs and `lib/` beside it, which a symlink would hide.
3. **Scoop writes one file.** [`ScoopManifest`](scoop/manifest.py) writes `hscaffold.json` in the bucket folder from a
   `ScoopDocument` model, made of a `ScoopArchitecture` and a `ScoopInstaller`. Its
   `architecture` entry for 64 bit holds the archive's address and hash, an `extract_dir` named after the archive, and
   `bin` names `hscaffold.exe`. The bucket file name is Proposed, as the specifications do not settle it.
4. **The hash is taken from the archive.** Each script reads the archive's bytes and writes their SHA-256: upper case
   for winget, lower case for Scoop. A changed archive therefore has another hash, and winget or Scoop refuses it at
   install ([REQ-T10-06](../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)).
5. **The workflow checks them.** The [`package-winget-scoop.yml`](../.github/workflows/package-winget-scoop.yml)
   workflow builds the Windows archive, writes both sets of manifests, serves `build` on `127.0.0.1:8765` with a local
   Python HTTP server, and validates the manifests there on a Windows runner. Publication is not in this workflow: it is
   T9.07's.

### The release pipeline

```mermaid
flowchart LR
    event[push or workflow_dispatch] --> plan[release/plan.py]
    plan --> decision{release tag, not a dry run?}
    decision -->|no| verify[build and verify, publish nothing]
    decision -->|yes| assets[release/assets.py checks the files]
    assets --> channels[Homebrew, winget and Scoop]
    channels --> push[release/push.sh per channel]
    push --> summary[release/summary.py]
    summary --> step[step summary and failures]
```

1. **The plan is read.** [`plan.py`](release/plan.py) (`ReleasePlan.main()`) reads the event, the type and the name of the
   ref, and whether the run is a dry run. A release tag, `v<x.y.z>`, equal to the project version publishes. Any other
   ref, and a dry run, build and verify everything and publish nothing. It writes the version, the tag and the publish
   flag to the workflow outputs.
2. **The assets are checked.** [`assets.py`](release/assets.py) (`ReleaseAssets`) lists the files one version must hold,
   checks the release folder against that list, and refuses a file of another version. With the list of attached files,
   it lists the files the GitHub release is still missing.
3. **Each channel is pushed.** [`push.sh`](release/push.sh) copies the files of one channel (the Homebrew formula, the
   winget or Scoop manifests) into its destination repository, and pushes a commit only when a file changed. An
   unconfigured destination is reported and nothing is published. The token travels in a header, never in a URL or in
   a printed line ([REQ-T08-03](../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
4. **The summary is written.** [`summary.py`](release/summary.py) (`ReleaseSummary`) writes the channel table, which
   says how each channel installs the version, and one sentence for each job that failed or was cancelled, to the
   standard output and the step summary. The state of each channel is a `ChannelState` model.

### The documentation site

```mermaid
flowchart LR
    mkdocs[mkdocs build --strict] --> site[site folder]
    site --> link[site/link.py]
    link -->|no broken link, exit 0| artifact[documentation-site artifact]
    link -->|broken link, exit 1| fail[pipeline stops]
    link -->|no folder, exit 2| fail
    plan[release/plan.py] --> target{site target}
    target -->|pages| pages[Pages artifact, publish-site]
    target -->|test| testsite[push to the test repository]
    target -->|none| nothing[no site job publishes]
```

1. **The site is built and its links checked.** [`link.py`](site/link.py) (`SiteLinkCheck`) is run by
   [`docs-site.yml`](../.github/workflows/docs-site.yml) on the folder `site`, named by `HSCAFFOLD_SITE_FOLDER`, after
   the strict MkDocs build. It reads each HTML page, collects the links, images and scripts that stay inside the site
   (`http:`, `https:`, `mailto:`, `data:`, `javascript:`, `tel:` and `//` are never fetched), and reports each one that
   leads to no file of the site. Its class `LinkParser` ([`parser.py`](site/parser.py)) collects those links, and
   `BrokenLink` ([`broken.py`](site/broken.py)) is the model of one report line, `<page>: <target>`.
2. **The exit codes.** `0` when no link is broken, `1` when one is, each on the standard output, and `2` when the folder
   does not exist, with the error on the standard output. The logs go to the standard error, so the answer stands
   alone. The sitemap is read only to name the public address of the site.
3. **The target of the site is planned.** [`plan.py`](release/plan.py) writes `site-target`: `pages` for a run that
   publishes, `test` for a site test tag `v<x.y.z>-site-test.<n>` equal to the project version, outside a dry run, and
   `none` for every other run. The release pipeline uses it to deploy to GitHub Pages or to push the site alone to the
   test repository, as [`release.yml`](../.github/workflows/release.yml) describes.

### The screencast

```mermaid
flowchart LR
    board[demo/storyboard.yaml] --> render[demo/render.sh]
    render --> record[text record and sample project]
    render --> vhs[VHS, the tape of the terminal scenes]
    render --> cards[Playwright, the title cards]
    vhs --> ffmpeg[ffmpeg, the captions burnt in]
    cards --> ffmpeg
    ffmpeg --> gif[GIF, committed to assets/demo/]
    ffmpeg --> mp4[MP4, a CI artefact]
```

1. **The script is the source.** [`storyboard.yaml`](demo/storyboard.yaml) holds the scenes, their captions and
   commands. [`render.sh`](demo/render.sh) writes the text record, the cards, the terminal recording and the two cuts.
2. **The outputs.** The GIF and the text record are committed in [`assets/demo/`](../assets/demo/README.md), and the
   MP4 is a CI artefact only. [`demo.yml`](../.github/workflows/demo.yml) renders them on each pull request that
   changes the film, and runs the checks of [`tests/layout/documentation/demo/`](../tests/layout/documentation/demo/README.md).

### The classes and entry scripts

| Item | File | Does |
| --- | --- | --- |
| `FreezeSetup` | [`freeze_setup.py`](freeze/freeze_setup.py) | Takes the repository root (found from its own path by default). `freeze()` calls cx_Freeze's `setup` with the `build_exe` command, the package `hscaffold`, the dist-info as an included file, the build folder `build/freeze` and `silent` output; cx_Freeze's errors propagate. Run as a script, it freezes at once |
| `BundledLicences` | [`bundled_licences.py`](freeze/bundled_licences.py) | Lists the runtime closure of `harness-scaffold` from the installed metadata, refuses a copyleft or unlicensed library, and `write()` copies `LICENSE`, the licence files and the `NOTICE` files into `build/freeze/` |
| `BuildArchive` | [`build_archive.py`](freeze/build_archive.py) | `name()` gives `hscaffold-<version>-<os>-<arch>` from the system and the machine, `suffix()` gives `.zip` on Windows and `.tar.gz` elsewhere, and `write()` packs the build into `build/archive/` after checking it holds a `LICENSE` file |
| `hscaffold_entry.py` | [`hscaffold_entry.py`](freeze/hscaffold_entry.py) | Has no class: its `__main__` block calls `HscaffoldCommand.main()`, so the frozen `hscaffold` is the console script |
| `RegistryListingEntry` | [`registry_listing_entry.py`](freeze/registry_listing_entry.py) | `listing()` gives the sorted names of every kind of the registry, keyed by the kind's value (and raises `SERegistryDuplicateNameError` when two packages declare one name for one kind), `text()` renders it as one JSON line with sorted keys, and the static `main()` configures the logs on stderr, so that standard output holds the listing alone, and writes it. It imports no target: it only reads the entry points |
| `WingetManifest` | [`winget/manifest.py`](winget/manifest.py) | Writes the three winget files of `Gpbcom.HarnessScaffold` (version, installer as a zip with a nested `hscaffold.exe`, locale) into `build/winget`, with the SHA-256 of the archive taken from its bytes. Each file is a `WingetFile` model. `HSCAFFOLD_ARCHIVE_BASE_URL` is required |
| `ScoopManifest` | [`scoop/manifest.py`](scoop/manifest.py) | Writes `hscaffold.json` into `build/scoop/bucket`, with the archive's address and its lower-case SHA-256 under the 64 bit architecture. Its document is a `ScoopDocument` model, with `ScoopArchitecture` and `ScoopInstaller` |
| `DistributionMetadata` | [`metadata.py`](pypi/metadata.py) | Reads the wheel and the source package that `uv build` wrote to `dist/`, and lists every way their metadata misses what PyPI must receive. Its headers are `MetadataHeader` models and its console scripts `ConsoleScript` models. Reads the environment variables of its `main()` only through the folder it is given |
| `PackageIndex` | [`index.py`](pypi/index.py) | Asks the JSON API of an index whether one version is published: `HSCAFFOLD_RELEASE_VERSION` is the version, `HSCAFFOLD_PACKAGE_INDEX` the index (PyPI by default), and `GITHUB_OUTPUT` and `GITHUB_STEP_SUMMARY` receive the answer |
| `ToolEnvironment` | [`environment.py`](pypi/environment.py) | Finds the interpreter of the environment that `uv tool install` or `pipx install` made, and checks the registry listing of that interpreter for a pack. The listing is a `RegistryListing` of `hscaffold.core.packaging.listing`, built by `RegistryListingFactory`, whose standard output is read as JSON and whose standard error is kept apart. `HSCAFFOLD_TOOL_FOLDER` is the environment's folder, `HSCAFFOLD_EXPECTED_PACK` the pack's name (`throwaway` by default). Its listing is `KindListing` models |
| `SamplePack` | [`sample.py`](pypi/sample.py) | Writes the source of a throw-away third-party language pack, a second Python project written at run time and never committed. `HSCAFFOLD_SAMPLE_FOLDER` is the folder to write (`build/sample-pack` by default) |
| `ChecksumFile` | [`sums.py`](checksums/sums.py) | Writes `SHA256SUMS` for the release folder: one SHA-256 line per archive, wheel and source package. `HSCAFFOLD_RELEASE_FOLDER` is the folder (`release` by default), and `GITHUB_STEP_SUMMARY` receives the answer |
| `SecretScan` | [`scan.py`](checksums/scan.py) | Searches the release folder, and every member of its archives, for a credential, a token or a private key, and reports each finding by location and kind only. Exit 0 when clean, 1 on a finding, 2 when the folder is missing |
| `verify.ps1` | [`verify.ps1`](checksums/verify.ps1) | The Windows check of `SHA256SUMS`: compares each file's `Get-FileHash` with its line and prints `OK` or `FAILED`. Exit 0 when every file passes, 1 when one fails, 2 when the sums are missing. It takes the folder as `-Folder` |

**Why the scripts are loaded by path.** The folder is named `packaging`, which is also the name of a library on the
Python package index. Nothing imports `packaging` as a package: the set-up and the entry scripts are run as files, so
that the library is never shadowed. `BundledLicences` reads `importlib.metadata` only for the same reason.

**The models of the scripts.** The data the scripts read and write is typed by Pydantic models, in
[`src/hscaffold/model/core/packaging/`](../src/hscaffold/model/core/packaging/), one folder per script family. The
scripts import them and define no dictionary of their own:

| Model | File | Used by |
| --- | --- | --- |
| `ChannelState` | [`release/state/state.py`](../src/hscaffold/model/core/packaging/release/state/state.py) | [`release/summary.py`](release/summary.py) |
| `HomebrewArchive` | [`homebrew/archive/archive.py`](../src/hscaffold/model/core/packaging/homebrew/archive/archive.py) | [`homebrew/formula.py`](homebrew/formula.py) |
| `WingetFile` | [`winget/file/file.py`](../src/hscaffold/model/core/packaging/winget/file/file.py) | [`winget/manifest.py`](winget/manifest.py) |
| `ScoopDocument`, `ScoopArchitecture`, `ScoopInstaller` | [`scoop/document/document.py`](../src/hscaffold/model/core/packaging/scoop/document/document.py), [`scoop/architecture/architecture.py`](../src/hscaffold/model/core/packaging/scoop/architecture/architecture.py), [`scoop/installer/installer.py`](../src/hscaffold/model/core/packaging/scoop/installer/installer.py) | [`scoop/manifest.py`](scoop/manifest.py) |
| `MetadataHeader` | [`pypi/header/header.py`](../src/hscaffold/model/core/packaging/pypi/header/header.py) | [`pypi/metadata.py`](pypi/metadata.py) |
| `ConsoleScript` | [`pypi/script/script.py`](../src/hscaffold/model/core/packaging/pypi/script/script.py) | [`pypi/metadata.py`](pypi/metadata.py) |
| `KindListing` | [`freeze/listing/listing.py`](../src/hscaffold/model/core/packaging/freeze/listing/listing.py) | [`pypi/environment.py`](pypi/environment.py) |

## 🕸️ Code graph

![graphify graph of packaging](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its most connected nodes are `BundledLicences`, the class that
writes the licences, `BuildArchive`, the class that packs the archive, and `FreezeSetup`, the class that drives
cx_Freeze.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder packaging
```

## 📁 Structure

```text
packaging/
├── README.md                          # This page
├── .graphify/                         # The code graph, drawn by readmes.py
├── freeze/
│   ├── freeze_setup.py                # FreezeSetup: the cx_Freeze set-up, run by CI and by hand
│   ├── bundled_licences.py            # BundledLicences: the licences of the bundled libraries
│   ├── build_archive.py               # BuildArchive: the archive of the frozen build
│   ├── hscaffold_entry.py             # Entry script of the hscaffold program
│   └── registry_listing_entry.py      # Entry script of the hscaffold-registry-listing program
├── homebrew/
│   ├── README.md                      # The Homebrew tap, its formula and its tests
│   ├── formula.py                     # HomebrewFormula: writes the formula from SHA256SUMS
│   └── hscaffold.rb.template          # Ruby template of the formula
├── checksums/
│   ├── sums.py                        # ChecksumFile: writes SHA256SUMS for the release folder
│   ├── scan.py                        # SecretScan: refuses a release holding a credential
│   └── verify.ps1                     # Windows check of SHA256SUMS with Get-FileHash
├── winget/
│   └── manifest.py                    # WingetManifest: the winget manifests of the Windows archive
├── scoop/
│   └── manifest.py                    # ScoopManifest: the Scoop bucket manifest of the Windows archive
├── release/
│   ├── plan.py                        # ReleasePlan: is this a release tag, which version, does the run publish
│   ├── assets.py                      # ReleaseAssets: is the list of files complete, which are still to attach
│   ├── summary.py                     # ReleaseSummary: the channel table and the failures of the pipeline
│   └── push.sh                        # Idempotent push of a channel's files to its destination repository
├── demo/
│   ├── README.md                      # The screencast: its sources, its render and its outputs
│   ├── storyboard.yaml                # The script of the screencast: scenes, captions, commands, style
│   ├── hscaffold-demo.tape            # The VHS tape of the terminal scenes, generated from the storyboard
│   ├── hscaffold-demo.vtt             # The captions, generated from the storyboard
│   ├── render.sh                      # Renders the cuts, the poster and the text record
│   └── card/                          # The title cards, as SVG
└── site/
    ├── link.py                        # SiteLinkCheck: the internal links of the built site, exit 0, 1 or 2
    ├── parser.py                      # LinkParser: collects the links, images and scripts of one HTML page
    └── broken.py                      # BrokenLink: one broken link, reported as page: target
```

## 🚀 Usage

On a laptop, from the repository root, build the frozen programs, add their licences and pack the archive, with no
Python on the path of the result:

```bash
uv sync --locked --group freeze --no-editable
uv run --no-sync python packaging/freeze/freeze_setup.py
uv run --no-sync python packaging/freeze/bundled_licences.py
uv run --no-sync python packaging/freeze/build_archive.py
uv sync --locked
```

The build is written to `build/freeze/`, with `hscaffold`, `hscaffold-registry-listing`, `LICENSE` and `licences/` in
it. The archive is written to `build/archive/`. The last `uv sync --locked` gives the environment back to the
development install.

To write and check the checksums of a release folder by hand, from the repository root, on each system:

```bash
HSCAFFOLD_RELEASE_FOLDER=release uv run --no-project python packaging/checksums/sums.py
HSCAFFOLD_RELEASE_FOLDER=release uv run --no-project python packaging/checksums/scan.py
cd release && sha256sum -c SHA256SUMS      # Linux
cd release && shasum -a 256 -c SHA256SUMS  # macOS
pwsh -File packaging/checksums/verify.ps1 -Folder release   # Windows
```

To generate the winget and Scoop manifests from a built Windows archive, serve the archive folder and run both scripts
with its address:

```bash
HSCAFFOLD_ARCHIVE_FOLDER=build/archive HSCAFFOLD_ARCHIVE_BASE_URL=http://127.0.0.1:8765 \
  HSCAFFOLD_RELEASE_VERSION=1.0.0 uv run --locked --no-dev python packaging/winget/manifest.py
HSCAFFOLD_ARCHIVE_FOLDER=build/archive HSCAFFOLD_ARCHIVE_BASE_URL=http://127.0.0.1:8765 \
  HSCAFFOLD_RELEASE_VERSION=1.0.0 uv run --locked --no-dev python packaging/scoop/manifest.py
```

The winget files are written to `build/winget/` and the Scoop manifest to `build/scoop/bucket/hscaffold.json`.

The release scripts of [`release/`](release/) run in the pipeline, by path: `plan.py` and `assets.py` with
`uv run --no-project python`, `summary.py` with `uv run --locked --no-dev python`, and `push.sh` with `bash`. Each one writes its answer to the standard output, its logs to the standard error, and reads its inputs
from the environment:

| Script | Environment variables | Exit codes |
| --- | --- | --- |
| `plan.py` | `GITHUB_EVENT_NAME`, `GITHUB_REF_TYPE`, `GITHUB_REF_NAME`, `HSCAFFOLD_DRY_RUN` (`true` for a dry run), `HSCAFFOLD_PYPROJECT` (`pyproject.toml` by default), `GITHUB_OUTPUT`, `GITHUB_STEP_SUMMARY` | `0` plan written, `1` the project file or the version is refused |
| `assets.py` | `HSCAFFOLD_RELEASE_VERSION` (required), `HSCAFFOLD_RELEASE_FOLDER` (`release` by default), `HSCAFFOLD_ATTACHED` (a file of the names already attached, optional), `GITHUB_STEP_SUMMARY` | `0` complete, `1` a file or folder is refused, `2` no version is given |
| `summary.py` | `HSCAFFOLD_RELEASE_VERSION`, `HSCAFFOLD_PUBLISH`, `GITHUB_SERVER_URL`, `GITHUB_REPOSITORY`, `HSCAFFOLD_TAP_REPOSITORY`, `HSCAFFOLD_WINGET_REPOSITORY`, `HSCAFFOLD_SCOOP_REPOSITORY`, `HSCAFFOLD_NEEDS` (the `needs` of the workflow as JSON), `HSCAFFOLD_RUN_JOBS` (a JSON-lines file of the jobs), `GITHUB_STEP_SUMMARY` | `0` summary written, `1` the jobs of the run cannot be read |
| `push.sh` | `REPOSITORY` (`owner/name`), `TOKEN`, `SOURCE`, `TARGET`, `VERSION`, `GITHUB_SERVER_URL`, `GITHUB_OUTPUT` | `0` published, already published or not configured, `1` the repository cannot be cloned or pushed, `2` the source folder does not exist |

`push.sh` writes `state=` to `GITHUB_OUTPUT`: `not-configured`, `already-published` or `published`.

## ✅ Testing

The frozen build and the archive are tested with the folders given to the tests:

```bash
HSCAFFOLD_FROZEN_BUILD=build/freeze HSCAFFOLD_FROZEN_ARCHIVE=build/archive uv run --no-sync pytest tests/packaging/freeze
```

The checksums are tested with `uv run pytest tests/packaging/checksum -n 2`.
The release scripts are tested with `uv run pytest tests/packaging/release -n 2`: the plan, the assets, the summary and
the push of each channel.
The winget and Scoop manifests are tested with `uv run pytest tests/packaging/winget tests/packaging/scoop -n 2`.
The Homebrew formula generator is tested with `uv run pytest tests/packaging/homebrew/formula -n 2`, and the tap is
tested on macOS and Linux by the `package-homebrew` workflow.

The tests are grouped by what they check: `binary/` for the frozen programs, `licence/` for the bundled licences,
`archive/` for the archive and its content, `workflow/` for the CI workflow, and `grammar/` for the grammar modules.
They run on a copy of the build, with a `PATH` that holds no Python, so that a missing library in the freeze shows up
here and not on a user's machine.

## 📖 Related documentation

- [T10, distribution](../docs/specs/03-technical/t10-distribution/README.md), and its requirements, among them
  [REQ-T10-01](../docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md).
- [REQ-T10-04, winget and Scoop](../docs/specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md)
  and [REQ-T10-06, checksums and signatures](../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md).
- [D17, install channels](../docs/specs/06-decisions/distribution/d17-install-channels.md) and
  [D8, Apache-2.0 licence](../docs/specs/06-decisions/vision/d8-apache-2-licence.md).
- [NFR-LIC-01 and NFR-LIC-02, licences of dependencies](../docs/specs/05-non-functional/licences-of-dependencies.md).
- [REQ-T01-05, packs and adapters found through a registry](../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md),
  and [REQ-T01-03, commands that can run again](../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).
- [NFR-PLAT-02, platforms](../docs/specs/05-non-functional/platforms.md) and
  [NFR-PERF-01, performance](../docs/specs/05-non-functional/performance.md).
- [The repository layout](../docs/specs/03-technical/repository-layout.md).
- [REQ-T10-06, checksums and signatures](../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md),
  and [REQ-T08-03, no credential in a configuration file or a log](../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md),
  which the credential scan checks.
- [Q4, code signing of the binaries](../docs/specs/07-questions/q4-code-signing-of-the-binaries.md), still open.
- [D17, install channels](../docs/specs/06-decisions/distribution/d17-install-channels.md), and
  [T10, distribution](../docs/specs/03-technical/t10-distribution/README.md).
- The [CI workflows](../.github/workflows/README.md), where the `package-binaries` and `package-checksums` workflows run.

**Proposed for P9 and later, not built here:** attaching the archives to a release (T9.07), publishing the Homebrew
formula to the tap on each release (T9.07), the publication of the winget and Scoop manifests
(T9.07), the install scripts (`install.sh` and
`install.ps1`), platform signing (Apple notarisation and Windows Authenticode, open question Q4) and the timing targets
of [NFR-PERF-01](../docs/specs/05-non-functional/performance.md).

<p align="center"><sub>Part of <a href="../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
