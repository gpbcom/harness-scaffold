# 🎫 T9.01: Binaries for every platform

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.01](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S23](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23), no fixed dates: the four package channels
- **Epic:** [E9.1 Distribution](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the seven channels and checks of T10, from the binaries to the one pipeline

## 🔭 What it delivers

- The cx_Freeze build of T0.10 extended to the whole engine, its packs and adapters, for Windows, macOS and Linux, each binary a single download that needs no Python, in `packaging/freeze/`, as [📌 REQ-T10-01 Frozen binaries for every platform](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md).
- The entry points of the first-party packs and adapters included, so that the registry finds them in the frozen binary, as [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).
- The workflow `.github/workflows/package-binaries.yml`, which builds and tests the binary on a runner of each of the three systems, as [📌 REQ-T10-01 Frozen binaries for every platform](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md#tests).

## 📚 Features, use cases and business rules

- [📜 D17 Install channels](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📜 D8 Apache-2.0 licence](../../specs/06-decisions/vision/d8-apache-2-licence.md)
- [📌 REQ-T10-01 Frozen binaries for every platform](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)

## 🏗️ Technical pages it builds on

- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md): the frozen binaries are the channel that the Homebrew, winget, Scoop and install-script channels download.
- [📌 REQ-T10-01 Frozen binaries for every platform](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md): the statement, acceptance criteria and tests of the binaries.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `packaging/` holds the cx_Freeze set-up.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds frozen binaries and a workflow, and changes no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the frozen binaries need no Python, on Windows x86-64 and on macOS and Linux (NFR-PLAT-02).
- [📜 Licences of dependencies](../../specs/05-non-functional/licences-of-dependencies.md#measure): no copyleft dependency is bundled in a binary, and the archive carries the Apache-2.0 licence (NFR-LIC-01, NFR-LIC-02).

## ☑️ Acceptance criteria

1. **Given** a clean runner of each of Windows, macOS and Linux with no Python on the path, **when** the downloaded binary runs `hscaffold --version`, **then** it prints the version and exits 0. ([📌 REQ-T10-01](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md))
2. **Given** the same runner and a sample `harness.yaml`, **when** `hscaffold init --config sample.yaml` runs from the binary on an empty folder, **then** the sample project is generated, the same as the Python package generates. ([📌 REQ-T10-01](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md))
3. **Given** the frozen binary, **when** the registry lists the packs and adapters, **then** the first-party ones are found through their entry points, the same as those declared in `pyproject.toml`, and their templates are found next to the binary. ([📌 REQ-T10-01](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), [📌 REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md))
4. **Given** the binary run twice, **when** `--version` is asked, **then** the outputs are the same. ([📌 REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md))
5. **Given** a built archive, **when** it is unpacked, **then** it holds the binary, the `LICENSE` of Apache-2.0 and the licences of its bundled libraries. ([📌 REQ-T10-01](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), [📜 D8](../../specs/06-decisions/vision/d8-apache-2-licence.md))
6. **Given** the binary, **when** it runs, **then** it writes nothing outside the folder it was told to write in and the user's configuration folder. ([📌 REQ-T10-01](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md))

## 🚫 Out of scope

- The attaching of the archives to a GitHub release on a tag, see [T9.07](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- The PyPI package, see [T9.02](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23).
- The Homebrew, winget and Scoop channels, see [T9.03](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23) and [T9.04](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23).
- The install scripts, see [T9.05](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- Checksums and signing, see [T9.06](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).

## 🧐 Assumptions

- The roadmap row asks for the three systems only; the archive names, the macOS arm64 and x86-64 split and Linux arm64 are Proposed in REQ-T10-01, and only the three systems of the roadmap are built here.
- The timing target of 2 seconds for `hscaffold --version` and the loading of third-party packs by the frozen binary are Proposed in REQ-T10-01, and are not acceptance criteria here.
- The archive name `hscaffold-<version>-<os>-<arch>` is Proposed, and the release pipeline of T9.07 applies it on a tag.
- Code signing is open ([Q4](../../specs/07-questions/q4-code-signing-of-the-binaries.md)), so the binaries are unsigned here.
