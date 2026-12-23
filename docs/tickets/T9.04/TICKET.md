# 🎫 T9.04: winget and Scoop

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.04](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S23](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23), no fixed dates: the four package channels
- **Epic:** [E9.1 Distribution](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the seven channels and checks of T10, from the binaries to the one pipeline

## 🔭 What it delivers

- The winget manifest files (version, installer and locale) in `packaging/winget/`, pointing to the Windows release binary and its SHA-256 hash, as [📌 REQ-T10-04 winget and Scoop](../../specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md).
- The Scoop bucket manifest in `packaging/scoop/`, pointing to the same binary and hash, as [📌 REQ-T10-04 winget and Scoop](../../specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md).
- A winget manifest that passes `winget validate`, and a Windows runner check that `scoop install` from the local bucket installs a working `hscaffold`, as [📌 REQ-T10-04 winget and Scoop](../../specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md).

## 📚 Features, use cases and business rules

- [📜 D17 Install channels](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📌 REQ-T10-04 winget and Scoop](../../specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md)
- [📌 REQ-T10-06 Checksums and signatures](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)

## 🏗️ Technical pages it builds on

- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md): winget and Scoop are two of the channels of the capability, produced beside the others by the one release pipeline.
- [📌 REQ-T10-04 winget and Scoop](../../specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md): the statement, acceptance criteria and tests of the two manifests.

## 🖥️ Screens touched

- ➖ No screen: the ticket delivers package manifests and builds no screen.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the channel's install is tested on its own system, Windows.

## ☑️ Acceptance criteria

1. **Given** a release, **when** the manifests are generated, **then** the winget files (version, installer and locale) and the Scoop manifest hold the URL of the Windows archive, its hash and the version. ([📌 REQ-T10-04](../../specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md), [📌 REQ-T10-06](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md))
2. **Given** the winget manifest, **when** `winget validate` runs, **then** it passes. ([📌 REQ-T10-04](../../specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md))
3. **Given** a Windows runner, **when** `scoop install` runs from the local bucket, **then** it installs a working `hscaffold` and `hscaffold --version` prints the version. ([📌 REQ-T10-04](../../specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md))
4. **Given** a Windows runner, **when** `winget install --manifest` runs from the local manifest, **then** `hscaffold --version` prints the version. ([📌 REQ-T10-04](../../specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md))
5. **Given** an archive with one byte changed, **when** a manifest installs it, **then** the install is refused because the hash differs. ([📌 REQ-T10-04](../../specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md), [📌 REQ-T10-06](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md))

## 🚫 Out of scope

- The pipeline step that writes the manifests on each release, the `autoupdate` update, the pull request to the community repository and the dry run that publishes nothing, see [T9.07](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- The Windows release binary, see [T9.01](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23).
- `SHA256SUMS` and signing, see [T9.06](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- The Homebrew tap, see [T9.03](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23).
- `install.ps1`, see [T9.05](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).

## 🧐 Assumptions

- The exact bucket name and the winget package identifier are decided with this ticket (Proposed): the manifests are tested from local paths, so the names are not needed to verify them.
- Until the binaries of T9.01 and the checksums of T9.06 exist, the tests use a test release's archive and hash.
- Criterion 6 of REQ-T10-04 (an `autoupdate` block and a pull request opened by the pipeline, both Proposed) and criterion 7 (dry run) are left to T9.07, which owns the pipeline.
- Whether the community repository accepts the winget package depends on its reviewers and is not tested here.
