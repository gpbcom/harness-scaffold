# 🎫 T9.02: PyPI package

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.02](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S23](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23), no fixed dates: the four package channels
- **Epic:** [E9.1 Distribution](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the seven channels and checks of T10, from the binaries to the one pipeline

## 🔭 What it delivers

- The built wheel and source package of `harness-scaffold`, with its metadata, its `hscaffold` entry point and its Apache-2.0 licence, in `packaging/pypi/` and `pyproject.toml`, as [📌 REQ-T10-02 PyPI package](../../specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md).
- The Python versions that Q1 decides, as [❓ Q1 Minimum Python version for PyPI installs](../../specs/07-questions/q1-minimum-python-version.md).
- The workflow `.github/workflows/package-pypi.yml`, which builds the package, checks it with `twine check` and publishes to the test index first (Proposed), as [📌 REQ-T10-02 PyPI package](../../specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md).

## 📚 Features, use cases and business rules

- [📜 D17 Install channels](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📜 D8 Apache-2.0 licence](../../specs/06-decisions/vision/d8-apache-2-licence.md)
- [📌 REQ-T10-02 PyPI package](../../specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)

## 🏗️ Technical pages it builds on

- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md): the PyPI package is one of the channels of the capability, produced beside the others by the one release pipeline.
- [📌 REQ-T10-02 PyPI package](../../specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md): the statement, acceptance criteria and tests of the package.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a package and its workflow, and changes no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the PyPI package must run on the Python versions that Q1 fixes, and a Python below the minimum is refused with the versions needed (NFR-PLAT-02).

## ☑️ Acceptance criteria

1. **Given** a clean environment on each of Windows, macOS and Linux, **when** `uv tool install` and, separately, `pipx install` of the built package run, **then** `hscaffold --version` prints the version. ([📌 REQ-T10-02](../../specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md))
2. **Given** the built wheel and source package, **when** `twine check` (or the equivalent) runs, **then** it reports no problem. ([📌 REQ-T10-02](../../specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md))
3. **Given** the built metadata, **when** it is read, **then** it holds the licence `Apache-2.0`, the Python versions that Q1 decides, the project URLs and the `hscaffold` entry point. ([📌 REQ-T10-02](../../specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md), [📜 D8](../../specs/06-decisions/vision/d8-apache-2-licence.md))
4. **Given** a Python version outside the supported ones, **when** the installer runs, **then** it refuses with the supported versions and installs nothing. ([📌 REQ-T10-02](../../specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md))
5. **Given** a third-party pack installed in the same tool environment, **when** the registry lists packs, **then** it finds it. ([📌 REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md))
6. **Given** a version already published for the tag, **when** the workflow runs again, **then** it publishes nothing twice and reports that the version exists. ([📌 REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md))

## 🚫 Out of scope

- The frozen binaries, see [T9.01](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23).
- The Homebrew, winget and Scoop channels, see [T9.03](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23) and [T9.04](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23).
- Checksums and signing, see [T9.06](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- The one release pipeline that calls this workflow on a tag, see [T9.07](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- The marketplace plugin that installs the engine from this package, see [T9.13](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).

## 🧐 Assumptions

- Q1 is still open: the supported Python versions are 3.11 and later, its proposed option, until the owner answers.
- Publishing to the test index first is Proposed in the roadmap and in REQ-T10-02, and is built as proposed.
- The roadmap row is the ticket's own list of what it delivers, so the real publishing to PyPI stays with the release pipeline of T9.07 and runs only on a real release tag.
