🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📦 [T10 Distribution](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T10-07 One release pipeline for every channel

# 📌 REQ-T10-07 One release pipeline for every channel

**Status:** ✅ specified

## 🗣️ Statement

Harness-Scaffold must build and publish every install channel from one workflow started by one tag, with a dry run that builds everything and publishes nothing, and with a failure at any step stopping the pipeline before anything is published.

## 💭 Why

Five channels built by hand drift: a version on PyPI that the Homebrew formula does not know, a checksum that fits no archive. [D17](../../../06-decisions/distribution/d17-install-channels.md) says one pipeline produces every channel. [UC-F6-06](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md) and [FL-F6-02](../../../02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md) describe the release flow of the tool for any project, and the pipeline of Harness-Scaffold's own release is built with it ([BR-F6-03](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md)).

## ☑️ Acceptance criteria

1. Given a version tag, when the workflow starts, then it builds the binaries of [REQ-T10-01](../../../03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) on the three systems, the wheel and the source distribution of [REQ-T10-02](../../../03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md), the formula, the manifests and the install scripts of [REQ-T10-03](../../../03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md) to [REQ-T10-05](../../../03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md), and `SHA256SUMS` of [REQ-T10-06](../../../03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md).
2. Given the built artefacts, when every build succeeded, then a verification step installs each channel's artefact on a clean machine of each system and runs `hscaffold --version`, before any publishing step starts.
3. Given a build or a verification that fails, when the workflow runs, then it stops, publishes nothing, and names the step and the system.
4. Given a tag that is not a release tag, or a run started as a dry run, when the workflow runs, then it builds and verifies everything and publishes nothing: no release, no upload, no commit to the tap.
5. Given a real release tag, when the workflow publishes, then the GitHub release, PyPI, the tap, the winget and Scoop manifests and the site of [REQ-T11-02](../../../03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md) are published, in one fixed order that puts PyPI and the release first.
6. Given a workflow run again on the same tag, when it finishes, then nothing is published twice and a half-published release is completed, not duplicated ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
7. Given the workflow, when it runs, then the credentials it needs come from the secret store of the Git host and are never printed in a log ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
8. Given the workflow, when it ends, then its summary lists each channel and the URL or the command that installs it.
9. Given a release, when the workflow runs, then it renders the screencast of [REQ-T11-09](../../t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) and attaches its MP4 and GIF to the GitHub release, puts the MP4 in the site before the site is built, stops before publishing if the published benchmark fails its release check ([REQ-T11-10](../../t11-documentation/requirements/req-t11-10-the-published-benchmark.md), criterion 21), and checks the README's links to the site and the release once they are published ([REQ-T11-08](../../t11-documentation/requirements/req-t11-08-the-readme-links-the-user-manual.md), criterion 8) (Proposed).

## 📊 Measure

A dry run on a test tag builds every artefact and publishes none: 0 publications. One tag produces all 5 channels, with the same version in each. Duration of the whole pipeline is recorded (no target).

## 🚦 Priority

Must.

## 🔗 Capabilities served

[T10 Distribution](../../../03-technical/t10-distribution/README.md) is the capability. It serves [F1 Project setup](../../../02-functional/f01-project-setup/README.md) and [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), and [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md) (the release flow that starts it), and publishes [T11 Documentation](../../../03-technical/t11-documentation/README.md)'s site.

## 🧪 Tests

- A dry run on a test tag in CI, which checks the list of artefacts and that no publishing step ran.
- A test that makes one build fail and expects that nothing was published.
- The install smoke tests of [REQ-T10-01](../../../03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) to [REQ-T10-05](../../../03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md) on clean machines of the three systems (T9.12, release 1.0).

## ❓ Open questions

[Q4](../../../07-questions/q4-code-signing-of-the-binaries.md) decides whether a signing step is part of the pipeline.

---

⬅️ [REQ-T10-06 Checksums and signatures](req-t10-06-checksums-and-signatures.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T10-08 A plugin in the AI coding tools' marketplaces](req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md)
