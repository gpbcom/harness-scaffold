<p align="center">
  <h1 align="center">📦 <code>packaging/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="cx_Freeze" src="https://img.shields.io/badge/freeze-cx__Freeze-0A9EDC">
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
> uploads them on Linux, Windows and macOS. Attaching the archives to a release (T9.07), code signing
> ([Q4](../docs/specs/07-questions/q4-code-signing-of-the-binaries.md)), the install channels and the timing targets
> stay **Proposed** for P9 and later, not built yet.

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
| The install channels the binaries are shipped through | [D17](../docs/specs/06-decisions/distribution/d17-install-channels.md) |
| The licence of the engine, which the build copies beside the programs | [D8](../docs/specs/06-decisions/vision/d8-apache-2-licence.md) |
| Licences of the dependencies: no copyleft library in the build | [NFR-LIC-01 and NFR-LIC-02](../docs/specs/05-non-functional/licences-of-dependencies.md) |
| Packs and adapters found through a registry, third-party ones included, which the frozen build must list too | [REQ-T01-05](../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md) |
| The whole distribution technical capability | [T10](../docs/specs/03-technical/t10-distribution/README.md) |

## 💼 Business logic

- **No Python needed.** A user who installs the engine from a binary does not have to install Python or manage an
  environment first ([REQ-T10-01](../docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)).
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
- **Supported platforms.** The three operating systems and their architectures are those of
  [NFR-PLAT-02](../docs/specs/05-non-functional/platforms.md).

## ⚙️ How it works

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

### The classes and entry scripts

| Item | File | Does |
| --- | --- | --- |
| `FreezeSetup` | [`freeze_setup.py`](freeze/freeze_setup.py) | Takes the repository root (found from its own path by default). `freeze()` calls cx_Freeze's `setup` with the `build_exe` command, the package `hscaffold`, the dist-info as an included file, the build folder `build/freeze` and `silent` output; cx_Freeze's errors propagate. Run as a script, it freezes at once |
| `BundledLicences` | [`bundled_licences.py`](freeze/bundled_licences.py) | Lists the runtime closure of `harness-scaffold` from the installed metadata, refuses a copyleft or unlicensed library, and `write()` copies `LICENSE`, the licence files and the `NOTICE` files into `build/freeze/` |
| `BuildArchive` | [`build_archive.py`](freeze/build_archive.py) | `name()` gives `hscaffold-<version>-<os>-<arch>` from the system and the machine, `suffix()` gives `.zip` on Windows and `.tar.gz` elsewhere, and `write()` packs the build into `build/archive/` after checking it holds a `LICENSE` file |
| `hscaffold_entry.py` | [`hscaffold_entry.py`](freeze/hscaffold_entry.py) | Has no class: its `__main__` block calls `HscaffoldCommand.main()`, so the frozen `hscaffold` is the console script |
| `RegistryListingEntry` | [`registry_listing_entry.py`](freeze/registry_listing_entry.py) | `listing()` gives the sorted names of every kind of the registry, keyed by the kind's value (and raises `SERegistryDuplicateNameError` when two packages declare one name for one kind), `text()` renders it as one JSON line with sorted keys, and the static `main()` configures the logs on stderr, so that standard output holds the listing alone, and writes it. It imports no target: it only reads the entry points |

**Why the scripts are loaded by path.** The folder is named `packaging`, which is also the name of a library on the
Python package index. Nothing imports `packaging` as a package: the set-up and the entry scripts are run as files, so
that the library is never shadowed. `BundledLicences` reads `importlib.metadata` only for the same reason.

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
└── freeze/
    ├── freeze_setup.py                # FreezeSetup: the cx_Freeze set-up, run by CI and by hand
    ├── bundled_licences.py            # BundledLicences: the licences of the bundled libraries
    ├── build_archive.py               # BuildArchive: the archive of the frozen build
    ├── hscaffold_entry.py             # Entry script of the hscaffold program
    └── registry_listing_entry.py      # Entry script of the hscaffold-registry-listing program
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

## ✅ Testing

The frozen build and the archive are tested with the folders given to the tests:

```bash
HSCAFFOLD_FROZEN_BUILD=build/freeze HSCAFFOLD_FROZEN_ARCHIVE=build/archive uv run --no-sync pytest tests/packaging/freeze
```

The tests are grouped by what they check: `binary/` for the frozen programs, `licence/` for the bundled licences,
`archive/` for the archive and its content, `workflow/` for the CI workflow, and `grammar/` for the grammar modules.
They run on a copy of the build, with a `PATH` that holds no Python, so that a missing library in the freeze shows up
here and not on a user's machine.

## 📖 Related documentation

- [T10, distribution](../docs/specs/03-technical/t10-distribution/README.md), and its requirements, among them
  [REQ-T10-01](../docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md).
- [D17, install channels](../docs/specs/06-decisions/distribution/d17-install-channels.md) and
  [D8, Apache-2.0 licence](../docs/specs/06-decisions/vision/d8-apache-2-licence.md).
- [NFR-LIC-01 and NFR-LIC-02, licences of dependencies](../docs/specs/05-non-functional/licences-of-dependencies.md).
- [REQ-T01-05, packs and adapters found through a registry](../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md),
  and [REQ-T01-03, commands that can run again](../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).
- [NFR-PLAT-02, platforms](../docs/specs/05-non-functional/platforms.md) and
  [NFR-PERF-01, performance](../docs/specs/05-non-functional/performance.md).
- [The repository layout](../docs/specs/03-technical/repository-layout.md).
- The [CI workflows](../.github/workflows/README.md), where the `package-binaries` workflow runs.

**Proposed for P9 and later, not built here:** attaching the archives to a release (T9.07), the Homebrew formula, the
winget and Scoop manifests, the install scripts (`install.sh` and `install.ps1`), signing (open question Q4) and the
timing targets of [NFR-PERF-01](../docs/specs/05-non-functional/performance.md).

<p align="center"><sub>Part of <a href="../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
