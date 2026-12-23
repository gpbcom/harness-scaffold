🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📦 [T10 Distribution](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T10-06 Checksums and signatures

# 📌 REQ-T10-06 Checksums and signatures

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must publish a checksum of every artefact of a release, checked by the install scripts and the package manifests, and must sign what [Q4](../../../07-questions/q4-code-signing-of-the-binaries.md) allows, starting with the provenance that the pipeline can produce itself.

## 💭 Why

A tool that writes files and runs agents on a developer's machine must be installed from artefacts that the person can verify. Unsigned binaries also trigger Gatekeeper and SmartScreen warnings: signing needs paid accounts and secrets in CI, which the owner has not decided ([Q4](../../../07-questions/q4-code-signing-of-the-binaries.md)).

## ☑️ Acceptance criteria

1. Given a release, when the pipeline runs, then the release holds `SHA256SUMS`, one line per artefact (the archives, the wheel and the source distribution).
2. Given `SHA256SUMS`, when `sha256sum -c` (Linux), `shasum -a 256 -c` (macOS) or a `Get-FileHash` comparison (Windows) runs, then it passes for every file, and a changed file fails.
3. Given the install scripts and the manifests of [REQ-T10-03](../../../03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md), [REQ-T10-04](../../../03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md) and [REQ-T10-05](../../../03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md), when they install, then each checks the hash of what it downloaded.
4. Given a release, when it is published, then the artefacts carry a signed provenance statement that the pipeline produced (Proposed: Sigstore signatures, as the proposed option of [Q4](../../../07-questions/q4-code-signing-of-the-binaries.md) says), and the manual says how to verify it.
5. Given platform signing (Apple notarisation, Windows Authenticode), when [Q4](../../../07-questions/q4-code-signing-of-the-binaries.md) is not decided, then it is not done, and the manual says the binaries are unsigned and why a system may warn.
6. Given a release, when its files are read, then no credential, token or private key is in any artefact or in the checksum file ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 📊 Measure

Share of artefacts with a checksum that verifies: 100 %. Share of artefacts with a provenance signature: 100 % once the signing step exists (Proposed); platform signing: not measured until [Q4](../../../07-questions/q4-code-signing-of-the-binaries.md) is answered.

## 🚦 Priority

Must for the checksums. Should for the provenance signature. Could for platform signing, which waits for [Q4](../../../07-questions/q4-code-signing-of-the-binaries.md).

## 🔗 Capabilities served

[T10 Distribution](../../../03-technical/t10-distribution/README.md) is the capability. It serves [F1 Project setup](../../../02-functional/f01-project-setup/README.md) and [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), and the choice of the people who verify before they install ([U04](../../../01-users/personas/u04-platform-engineer.md)).

## 🧪 Tests

- A job that runs the verification command of each system on the artefacts of a test release, and a test that changes a byte and expects the failure.
- A scan of every artefact for secrets (Proposed tool: the one of [REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- A job that verifies the provenance signature with the published command, once it exists.

## ❓ Open questions

[Q4](../../../07-questions/q4-code-signing-of-the-binaries.md): whether the binaries are signed by the platforms, and who pays for the certificates. The proposed answer, checksums and Sigstore signatures first, is the one this page follows.

---

⬅️ [REQ-T10-05 Install scripts](req-t10-05-install-scripts.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T10-07 One release pipeline for every channel](req-t10-07-one-release-pipeline-for-every-channel.md)
