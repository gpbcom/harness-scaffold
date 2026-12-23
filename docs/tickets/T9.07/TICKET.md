# 🎫 T9.07: One release pipeline for every channel

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.07](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S24](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24), no fixed dates (sprints are ordering groups): The scripts, the trust checks and the one pipeline, with the technical documentation, the marketplace plugin and the head-to-head
- **Epic:** [E9.1 Distribution](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): The seven channels and checks of T10, from the binaries to the one pipeline

## 🔭 What it delivers

- One workflow, `.github/workflows/release.yml`, started by one tag, that builds the binaries on the three systems, the PyPI package, the Homebrew formula, the winget and Scoop manifests and the install scripts, writes the checksums, and attaches or publishes each, as [REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md) states and [D17](../../specs/06-decisions/distribution/d17-install-channels.md) decides.
- A verification step, before any publishing step, that installs each channel's artefact on a clean machine of each system and runs `hscaffold --version`, as [REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md) criterion 2 states.
- Publishing steps that run only on a real release tag, and a dry run that builds and verifies everything and publishes nothing, as criteria 4 and 5 of the same requirement state.
- A summary at the end of the workflow that lists each channel and the URL or the command that installs it, as criterion 8 of the same requirement states.

## 📚 Features, use cases and business rules

- [📌 REQ-T10-07 One release pipeline for every channel](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)
- [📌 REQ-T10-06 Checksums and signatures](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📜 D17 Install channels](../../specs/06-decisions/distribution/d17-install-channels.md): "One release pipeline produces every channel".
- [📝 UC-F6-06 Release a version](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): the release flow the pipeline of this tool's own release is built with.
- [🔀 FL-F6-02 Release a version](../../specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md): the steps of that flow.
- [📏 BR-F6-03 A release reaches the main branch by itself](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md)

## 🏗️ Technical pages it builds on

- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md): every channel is "all produced by one release pipeline from one tag".
- [🏗️ Layout](../../technical/layout.md): `.github/workflows/` holds "the release pipeline".

## 🖥️ Screens touched

- ➖ No screen: the ticket adds a workflow, and no front end.

## 📊 Budgets touched

- [🔐 Security](../../specs/05-non-functional/security.md): NFR-SEC-09, artefacts of a release without a checksum: 0, and secrets found in the output and the logs: 0.
- [📜 Licences of dependencies](../../specs/05-non-functional/licences-of-dependencies.md): NFR-LIC-01, the wheel, the binary archives and the manifests of a release each carry the licence text or declare the licence.

## ☑️ Acceptance criteria

1. **Given** a version tag, **when** the workflow starts, **then** it builds the binaries on the three systems, the wheel and the source distribution, the Homebrew formula, the winget and Scoop manifests, the install scripts and `SHA256SUMS`, all with the same version. ([📌 REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md), [📏 BR-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md))
2. **Given** every build succeeded, **when** the verification step runs, **then** each channel's artefact is installed on a clean machine of each system and `hscaffold --version` runs, before any publishing step starts. ([📌 REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md))
3. **Given** a build or a verification that fails, **when** the workflow runs, **then** it stops, publishes nothing, and names the step and the system. ([📌 REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md))
4. **Given** a tag that is not a release tag, or a run started as a dry run, **when** the workflow runs, **then** it builds and verifies everything and publishes nothing: no release, no upload, no commit to the tap. ([📌 REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md))
5. **Given** a real release tag, **when** the workflow publishes, **then** the GitHub release, PyPI, the tap and the winget and Scoop manifests are published in one fixed order that puts PyPI and the release first (Proposed). ([📌 REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md))
6. **Given** a workflow run again on the same tag, **when** it finishes, **then** nothing is published twice and a half-published release is completed, not duplicated. ([📌 REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md))
7. **Given** the workflow, **when** it runs, **then** the credentials it needs come from the secret store of the Git host and no log prints one. ([📌 REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md))
8. **Given** the workflow, **when** it ends, **then** its summary lists each channel and the URL or the command that installs it. ([📌 REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md))

## 🚫 Out of scope

- Publishing the documentation site from the release pipeline, see [T9.10](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).
- The 1.0 release itself and its install smoke tests on clean machines, see [T9.12](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).
- The plugin in the marketplaces of the AI coding tools, see [T9.13](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- Platform signing of the binaries while the question is open, see [Q4](../../specs/07-questions/q4-code-signing-of-the-binaries.md).

## 🧐 Assumptions

- [❓ Q4](../../specs/07-questions/q4-code-signing-of-the-binaries.md) is open, so the pipeline has no platform signing step, only the checksums and the signed provenance of T9.06.
- REQ-T10-07 and T10 are still proposed, and the publishing order is marked "(Proposed)": they are followed as written.
- Criterion 5 of REQ-T10-07 also names the documentation site. It is left to T9.10, whose roadmap row publishes it by the release pipeline and names `release.yml`.
- The roadmap row names only `.github/workflows/release.yml`. If a packaging workflow of T9.01 to T9.04 cannot be called by it as it stands, the smallest change that makes it callable is taken to be part of this ticket.
- Where the Homebrew tap, the winget manifests and the Scoop bucket are published is not decided (Proposed in the roadmap for the tap). No address or repository is invented.
- A "release tag" is read as the version tag of the release flow of UC-F6-06. A dry run on a test tag is the proof, and no real release is made by this ticket.
- The third-party notices file of NFR-LIC-04 is Proposed and neither the roadmap row nor REQ-T10-07 asks for it, so it is not built here.
