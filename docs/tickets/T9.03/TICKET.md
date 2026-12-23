# 🎫 T9.03: Homebrew tap

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.03](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S23](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23), no fixed dates: the four package channels
- **Epic:** [E9.1 Distribution](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the seven channels and checks of T10, from the binaries to the one pipeline

## 🔭 What it delivers

- The Homebrew formula for macOS and Linux, in `packaging/homebrew/`, which downloads the release binary of each platform and checks it against its SHA-256 from `SHA256SUMS`, as [📌 REQ-T10-03 Homebrew tap](../../specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md).
- A formula that passes `brew test hscaffold` and `brew audit --strict`, and that Homebrew refuses when the archive's checksum differs, as [📌 REQ-T10-03 Homebrew tap](../../specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md).
- A tap README that says how to add the tap and install, in the shape of the project README, as [📌 REQ-T10-03 Homebrew tap](../../specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md).

## 📚 Features, use cases and business rules

- [📜 D17 Install channels](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📌 REQ-T10-03 Homebrew tap](../../specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md)
- [📌 REQ-T10-01 Frozen binaries for every platform](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)
- [📌 REQ-T10-06 Checksums and signatures](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)
- [📌 REQ-T10-07 One release pipeline for every channel](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)

## 🏗️ Technical pages it builds on

- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md): the Homebrew tap is one of the channels of the capability, produced beside the others by the one release pipeline.
- [📌 REQ-T10-03 Homebrew tap](../../specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md): the statement, acceptance criteria and tests of the formula.
- [🏗️ Repository layout](../../technical/layout.md): `packaging/` holds the Homebrew, winget and Scoop manifests.

## 🖥️ Screens touched

- ➖ No screen: the ticket delivers a package manifest and builds no screen.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): install by Homebrew works on 2 systems of 2 (macOS and Linux), and `brew audit` and `brew test` report no problem.

## ☑️ Acceptance criteria

1. **Given** a release, **when** the formula is generated, **then** it holds the version, the URL of each platform's archive and its SHA-256 from `SHA256SUMS`. ([📌 REQ-T10-03](../../specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md), [📌 REQ-T10-06](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md))
2. **Given** a clean macOS runner and a clean Linux runner, **when** `brew install` of the formula runs from the local tap, **then** it installs the binary and `hscaffold --version` prints the version. ([📌 REQ-T10-03](../../specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md), [📌 REQ-T10-01](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md))
3. **Given** the formula, **when** `brew test hscaffold` runs, **then** it passes. ([📌 REQ-T10-03](../../specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md))
4. **Given** the formula, **when** `brew audit --strict` runs, **then** it reports nothing. ([📌 REQ-T10-03](../../specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md))
5. **Given** an archive with one byte changed, **when** the formula installs it, **then** Homebrew refuses it because the checksum differs. ([📌 REQ-T10-03](../../specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md), [📌 REQ-T10-06](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md))
6. **Given** the tap, **when** its README is opened, **then** it says how to add the tap and install. ([📌 REQ-T10-03](../../specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md))

## 🚫 Out of scope

- The pipeline step that commits or opens a pull request to the tap on each release, and the dry run that changes nothing in the tap, see [T9.07](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- The release binaries, see [T9.01](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23).
- `SHA256SUMS` and signing, see [T9.06](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- The winget manifest and the Scoop bucket, see [T9.04](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23).

## 🧐 Assumptions

- Where the tap repository lives is not decided: the roadmap proposes its own repository of the project's organisation (Proposed). This ticket delivers only the formula and its tap README under `packaging/homebrew/`, and creates no repository.
- The exact tap name is decided with this ticket (Proposed): the formula is tested from a local tap path, so the name is not needed to verify it.
- Until the binaries of T9.01 and the checksums of T9.06 exist, the tests use a test release's archives and checksums.
- Acceptance criterion 6 of REQ-T10-03 (formula updated by the pipeline, never by hand) is left to T9.07, which owns the pipeline.
