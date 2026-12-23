🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📦 [T10 Distribution](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T10-04 winget and Scoop

# 📌 REQ-T10-04 winget and Scoop

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must provide a winget manifest and a Scoop bucket manifest for Windows, pointing to the release binary and its SHA-256 hash, so that `winget install` and `scoop install hscaffold` install it.

## 💭 Why

Windows teams install tools with winget or Scoop ([D17](../../../06-decisions/distribution/d17-install-channels.md)). Both manifests point to the same release binary as the other channels, with the hash of [REQ-T10-06](../../../03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md).

## ☑️ Acceptance criteria

1. Given a release, when the pipeline runs, then it writes the winget manifest files (version, installer and locale) and the Scoop manifest, with the URL of the Windows archive, its hash and the version.
2. Given the winget manifest, when `winget validate` runs, then it passes.
3. Given a Windows runner, when `scoop install` runs from the local bucket, then `hscaffold --version` prints the version.
4. Given a Windows runner, when `winget install` runs from the local manifest (`winget install --manifest`), then `hscaffold --version` prints the version.
5. Given a changed archive, when the manifest installs it, then the install is refused because the hash differs.
6. Given a new release, when the pipeline runs, then the Scoop manifest carries the means to update (Proposed: an `autoupdate` block), and the winget manifest is prepared for submission to the community repository by a pull request opened by the pipeline (Proposed), never by hand.
7. Given a dry run, when the pipeline runs, then it builds the manifests and publishes nothing ([REQ-T10-07](../../../03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)).

## 📊 Measure

Install by winget and by Scoop works on a clean Windows runner, 2 of 2, and `winget validate` reports nothing.

## 🚦 Priority

Should: the binary and `install.ps1` already cover Windows, but [D17](../../../06-decisions/distribution/d17-install-channels.md) names both channels.

## 🔗 Capabilities served

[T10 Distribution](../../../03-technical/t10-distribution/README.md) is the capability. It serves [F1 Project setup](../../../02-functional/f01-project-setup/README.md) and [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md).

## 🧪 Tests

- A Windows job that validates the manifest, then installs from the local manifest and from the local bucket.
- A hash-change test as for [REQ-T10-03](../../../03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md).

## ❓ Open questions

None. Whether the winget package is accepted by the community repository depends on its reviewers, not on this tool.

---

⬅️ [REQ-T10-03 Homebrew tap](req-t10-03-homebrew-tap.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T10-05 Install scripts](req-t10-05-install-scripts.md)
