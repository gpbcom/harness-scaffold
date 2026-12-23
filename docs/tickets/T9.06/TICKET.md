# 🎫 T9.06: Checksums and signing

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.06](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S24](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24), no fixed dates (sprints are ordering groups): The scripts, the trust checks and the one pipeline, with the technical documentation, the marketplace plugin and the head-to-head
- **Epic:** [E9.1 Distribution](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): The seven channels and checks of T10, from the binaries to the one pipeline

## 🔭 What it delivers

- A checksum file, `SHA256SUMS`, for every artefact of a release (the archives, the wheel and the source distribution), written by the release job, as [REQ-T10-06](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md) criterion 1 states.
- The checksum check on each system: `sha256sum -c`, `shasum -a 256 -c` or a `Get-FileHash` comparison passes on each file, and a changed artefact fails it.
- The checksum file is the one the install scripts and the package manifests check, as criterion 3 of the same requirement states.
- The signature of the artefacts as far as [Q4](../../specs/07-questions/q4-code-signing-of-the-binaries.md) decides. Until it is decided, only the checksums and the pipeline's signed provenance are in scope (Proposed in the roadmap row).
- The work is in `packaging/checksums/` and `.github/workflows/package-checksums.yml`, as the roadmap row says.

## 📚 Features, use cases and business rules

- [📌 REQ-T10-06 Checksums and signatures](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)
- [📜 D17 Install channels](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T10-06 Checksums and signatures](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md): the checksum file, its verification on each system, the provenance and the no-credential check.
- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md): the capability, whose release the checksum step belongs to.

## 🖥️ Screens touched

- ➖ No screen: the ticket adds packaging files and a workflow, and no front end.

## 📊 Budgets touched

- [🔐 Security](../../specs/05-non-functional/security.md): NFR-SEC-09, what the tool downloads is verified, and the measure of artefacts of a release without a checksum: 0.

## ☑️ Acceptance criteria

1. **Given** a release, **when** the release job runs, **then** it writes `SHA256SUMS` with one line per artefact (the archives, the wheel and the source distribution). ([📌 REQ-T10-06](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md))
2. **Given** `SHA256SUMS`, **when** `sha256sum -c` (Linux), `shasum -a 256 -c` (macOS) or a `Get-FileHash` comparison (Windows) runs, **then** it passes for every file, and a changed file fails. ([📌 REQ-T10-06](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md))
3. **Given** a release, **when** it is published, **then** the artefacts carry the signed provenance statement the pipeline produced, and the manual's way to verify it is left to its own ticket. ([📌 REQ-T10-06](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md))
4. **Given** platform signing (Apple notarisation, Windows Authenticode) and [Q4](../../specs/07-questions/q4-code-signing-of-the-binaries.md) not decided, **when** the release is built, **then** no platform signing is done. ([📌 REQ-T10-06](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md))
5. **Given** a release, **when** its files are read, **then** no credential, token or private key is in any artefact or in the checksum file. ([📌 REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md))

## 🚫 Out of scope

- The install scripts that check the checksum and refuse a tampered binary, see [T9.05](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- The Homebrew, winget and Scoop manifests that carry the hash, see [T9.03](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23) and [T9.04](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23).
- The one pipeline that calls the checksum step on a tag, see [T9.07](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- The manual's page on verifying the provenance, see [T9.08](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).

## 🧐 Assumptions

- [❓ Q4](../../specs/07-questions/q4-code-signing-of-the-binaries.md) is open, so platform signing is not built, and only the checksums and the pipeline's signed provenance are in scope, as the roadmap row says (Proposed).
- The provenance is taken as Sigstore signatures, the proposed option of Q4; the exact tool is not settled.
- The roadmap row's "Done when" is taken as criteria 1 and 2, completed by criteria 4 to 6 of REQ-T10-06.
- `docs/technical/` holds no page on checksums, so the technical pages are those of `docs/specs/03-technical/`.
- The ticket graph gives T9.06 the prerequisites T9.01 and T9.02, whose artefacts it covers.
