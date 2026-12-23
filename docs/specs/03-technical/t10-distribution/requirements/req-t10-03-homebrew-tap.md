🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📦 [T10 Distribution](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T10-03 Homebrew tap

# 📌 REQ-T10-03 Homebrew tap

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must provide a Homebrew formula in a tap that the project's organisation owns, so that `brew install <organisation>/tap/hscaffold` installs the release binary on macOS and Linux and `brew upgrade` brings a new version.

## 💭 Why

Homebrew is how many macOS and Linux developers install command-line tools ([D17](../../../06-decisions/distribution/d17-install-channels.md)). The formula does not build the tool: it downloads the frozen binary of [REQ-T10-01](../../../03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) and checks it against the checksum of [REQ-T10-06](../../../03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md).

## ☑️ Acceptance criteria

1. Given a release, when the pipeline runs, then the tap holds a formula for that version, with the URL of each platform's archive and its SHA-256 from `SHA256SUMS`.
2. Given a clean macOS runner and a clean Linux runner, when `brew install` of the formula runs from the tap, then `hscaffold --version` prints the version.
3. Given the formula, when `brew test hscaffold` runs, then it passes.
4. Given the formula, when `brew audit --strict` runs, then it reports nothing.
5. Given a changed archive, when the formula installs it, then Homebrew refuses it because the checksum differs.
6. Given a new release, when the pipeline runs, then the formula is updated by a commit or a pull request to the tap, never by hand, and a dry run changes nothing in the tap ([REQ-T10-07](../../../03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)).
7. Given the tap, when it is opened, then it holds a README in the shape of [REQ-T11-01](../../../03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md) that says how to add it and install.

## 📊 Measure

Install by Homebrew works on 2 systems of 2 (macOS and Linux), `brew audit` and `brew test` report no problem.

## 🚦 Priority

Should: the first version needs it because [D17](../../../06-decisions/distribution/d17-install-channels.md) names it, but the binaries and the install scripts already cover the same machines.

## 🔗 Capabilities served

[T10 Distribution](../../../03-technical/t10-distribution/README.md) is the capability. It serves [F1 Project setup](../../../02-functional/f01-project-setup/README.md) and [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md).

## 🧪 Tests

- A job on a macOS and a Linux runner that taps the formula from a local path, installs, runs `brew test` and `brew audit`.
- A test that changes one byte of the archive and expects the install to fail.

## ❓ Open questions

None. Where the tap repository lives is not decided: its own repository of the project's organisation is proposed by the P9 phase page (T9.03).

---

⬅️ [REQ-T10-02 PyPI package](req-t10-02-pypi-package.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T10-04 winget and Scoop](req-t10-04-winget-and-scoop.md)
