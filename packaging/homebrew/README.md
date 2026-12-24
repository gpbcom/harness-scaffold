<p align="center">
  <h1 align="center">🍺 <code>packaging/homebrew/</code></h1>
</p>

<p align="center">
  <img alt="Homebrew" src="https://img.shields.io/badge/install-Homebrew-FBB040?logo=homebrew&logoColor=white">
  <img alt="Platforms: macOS and Linux" src="https://img.shields.io/badge/platforms-macOS%20%7C%20Linux-555555">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The Homebrew tap</b> of <b>Harness-Scaffold</b> lets a person on macOS or Linux install the <code>hscaffold</code>
  command with <b>one</b> <code>brew</code> line. The formula points to the frozen archives of the release and checks
  each one against its <b>SHA-256</b> sum, so Homebrew refuses an archive that has changed.
</p>

> [!NOTE]
> **Status:** the formula generator, its Ruby template and their tests are built, and the `package-homebrew` workflow
> tests them on Linux and macOS against a local tap. The tap name `gpbcom/tap` is **Proposed**, not decided
> ([REQ-T10-03](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md)). Publishing
> the formula to the tap on each release (T9.07) and the `SHA256SUMS` of a real release (T9.06) come next.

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

This folder holds the Homebrew formula of the `hscaffold` command. A formula is a Ruby file that tells Homebrew where
to download a program, which checksum to expect and how to install it. The formula of each release is written from
the `SHA256SUMS` file of that release by [`formula.py`](formula.py), from the template
[`hscaffold.rb.template`](hscaffold.rb.template). The people who install the engine with Homebrew use it, through the
tap; the maintainers of the release pipeline write it.

The tap is one of the install channels of [D17](../../docs/specs/06-decisions/distribution/d17-install-channels.md).
It ships the frozen programs built by [`packaging/freeze/`](../freeze/), not a Python package, so a Homebrew user does
not need Python. The folder sits in the [repository layout](../../docs/specs/03-technical/repository-layout.md) beside
the other packaging scripts.

| Delivers | Specification |
| --- | --- |
| A Homebrew tap that installs the frozen `hscaffold` on macOS and Linux | [REQ-T10-03](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md) |
| The frozen archives the formula points to, one per system and architecture | [REQ-T10-01](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) |
| The checksums and the refusal of a changed archive | [REQ-T10-06](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md) |
| The install channels the tap is one of | [D17](../../docs/specs/06-decisions/distribution/d17-install-channels.md) |
| The whole distribution technical capability | [T10](../../docs/specs/03-technical/t10-distribution/README.md) |

## 💼 Business logic

- **One line to install.** A user on macOS or Linux who has Homebrew installs the engine with
  `brew install gpbcom/tap/hscaffold`, and no Python is needed ([REQ-T10-03](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md)).
- **One line to upgrade.** `brew upgrade hscaffold` moves the user to the new release, as Homebrew does for every
  formula of its tap.
- **A changed archive is refused.** Each archive is checked against its SHA-256 sum from the `SHA256SUMS` of the
  release, and Homebrew refuses an archive whose sum differs ([REQ-T10-06](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)).
- **The same programs as the other channels.** The formula installs the archive that the release ships, so the tap
  gives the same program as the binaries and the other channels ([D17](../../docs/specs/06-decisions/distribution/d17-install-channels.md)).
- **Supported systems.** macOS and Linux, on the Intel and the ARM processors of each, as the release archives are
  built ([REQ-T10-01](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)).
- **The binaries are unsigned.** Code signing is an open question ([Q4](../../docs/specs/07-questions/q4-code-signing-of-the-binaries.md)),
  so the formula relies on the checksum alone.

## ⚙️ How it works

```mermaid
flowchart LR
    sums[(SHA256SUMS of the release)] --> formula[formula.py: HomebrewFormula]
    template[hscaffold.rb.template] --> formula
    env[HSCAFFOLD_RELEASE_VERSION and URL] --> formula
    formula --> rb[(build/homebrew/hscaffold.rb)]
    rb --> tap[gpbcom/homebrew-tap, on each release]
    rb --> test[brew test, in the package-homebrew workflow]
```

1. **The sums are read.** `HomebrewFormula.archives()` reads `SHA256SUMS` and keeps the lines of the four archives of
   the version, each as a `HomebrewArchive` model: `hscaffold-<version>-<platform>.tar.gz` for `macos-arm64`, `macos-x86_64`, `linux-arm64` and
   `linux-x86_64` ([`formula.py`](formula.py)). A malformed line, a blank version or a missing archive stops the
   generator with an error.
2. **The URLs are built.** The base address of the archives is the GitHub release of the version, unless
   `HSCAFFOLD_RELEASE_URL` gives another one. Each archive's URL is that base address and its name.
3. **The template is filled.** `HomebrewFormula.text()` groups the archives by system (`on_macos`, `on_linux`) and by
   processor (`on_arm`, `on_intel`), then fills [`hscaffold.rb.template`](hscaffold.rb.template) with the version and
   the blocks. The template is read with `string.Template`, so a placeholder that is missing stops the generator.
4. **The formula is written.** `HomebrewFormula.write()` writes `hscaffold.rb` with Unix line endings, to
   `build/homebrew/` unless `HSCAFFOLD_FORMULA_FOLDER` names another folder. Running it again on the same inputs writes
   the same bytes.
5. **The formula installs the program.** The template's `install` method copies the frozen program into `libexec` and
   writes a `hscaffold` script in `bin` with `write_exec_script`. Its `test` block runs `hscaffold --version` and checks
   that the version is printed.

Its environment variables are:

| Variable | Does |
| --- | --- |
| `HSCAFFOLD_RELEASE_VERSION` | The release version, required |
| `HSCAFFOLD_RELEASE_SUMS` | The path of the `SHA256SUMS` file, required |
| `HSCAFFOLD_RELEASE_URL` | The base address of the archives, the GitHub release of the version by default |
| `HSCAFFOLD_FORMULA_FOLDER` | The folder that receives `hscaffold.rb`, `build/homebrew` by default |

The generator logs to the standard error, so its standard output holds the path of the formula alone. It imports the `HomebrewArchive` model of `hscaffold`, so it runs in the project's environment: the release pipeline
runs it by path with `uv run --locked --no-dev python`.

## 🕸️ Code graph

![graphify graph of homebrew](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder packaging/homebrew
```

## 📁 Structure

```text
homebrew/
├── README.md                    # This page
├── formula.py                   # HomebrewFormula: writes the formula from SHA256SUMS
└── hscaffold.rb.template        # Ruby template of the formula, filled with the version and the archives
```

## 🚀 Usage

Write the formula of a release from its checksums, from the repository root:

```bash
HSCAFFOLD_RELEASE_VERSION=1.2.3 HSCAFFOLD_RELEASE_SUMS=SHA256SUMS uv run --locked --no-dev python packaging/homebrew/formula.py
```

A user installs it from the tap:

```bash
brew tap gpbcom/tap
brew install gpbcom/tap/hscaffold
hscaffold --version
```

## ✅ Testing

The generator is tested with:

```bash
uv run pytest tests/packaging/homebrew/formula -n 2
```

The `package-homebrew` workflow ([`.github/workflows/package-homebrew.yml`](../../.github/workflows/package-homebrew.yml))
runs the local-tap tests on `ubuntu-latest` and `macos-latest`. It sets `HSCAFFOLD_FROZEN_ARCHIVE` to the archive of
the frozen build and `HSCAFFOLD_BREW_TAP` to a local tap, so that `brew install` and `brew test` run against the real
archive, without a published tap.

## 📖 Related documentation

- [T10, distribution](../../docs/specs/03-technical/t10-distribution/README.md), and its requirements
  [REQ-T10-03, the Homebrew tap](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md),
  [REQ-T10-06, checksums and signatures](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)
  and [REQ-T10-07, one release pipeline for every channel](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md).
- [D17, install channels](../../docs/specs/06-decisions/distribution/d17-install-channels.md).
- [The packaging folder](../README.md), with the frozen programs the formula installs.
- [The CI workflows](../../.github/workflows/README.md), where `package-homebrew` runs.

<p align="center"><sub>Part of <a href="../README.md">packaging</a>, Harness-Scaffold · Apache-2.0</sub></p>
