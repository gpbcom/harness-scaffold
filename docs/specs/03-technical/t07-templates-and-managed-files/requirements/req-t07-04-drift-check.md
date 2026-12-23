🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📄 [T7 Templates and managed files](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T07-04 Drift check

# 📌 REQ-T07-04 Drift check

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A drift check must compare each managed file with its hash in the manifest, list every file that was edited by hand or is missing, and exit non-zero, without writing anything.

## 💭 Why

[D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md): CI fails when a managed file was edited by hand, so that the edit moves to an override and an upgrade is safe ([BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)). The same check serves `hscaffold doctor` ([UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md)) and [UC-F3-04](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md).

## ☑️ Acceptance criteria

1. Given a managed file edited by hand, when the check runs, then it lists the file as drifted and exits with `1`.
2. Given a managed file deleted, when the check runs, then it lists it as missing and exits with `1`.
3. Given only a file of the overrides folder changed, when the check runs, then there is no drift.
4. Given a file whose only difference is CRLF against LF, or a byte order mark, when the check runs, then there is no drift ([REQ-T07-05](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)).
5. Given nothing changed, when the check runs, then it prints nothing but a short "No drift." and exits with `0`.
6. Given the check, when it runs, then it reads the manifests and files and writes nothing, needs no network and no credential, and runs in CI and in a pre-commit hook.
7. Given a newer template than the manifest's, when the check runs, then the file is reported as outdated, not as drifted.
8. Given `hscaffold doctor --drift-only`, when it runs, then it runs this check and nothing else.

## 📊 Measure

False positives on a clean tree after a generation on another system: 0. Drifted files that go unreported in the test corpus: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md).

## 🧪 Tests

A test generates a project, edits, deletes and overrides a file, and changes its line endings, in turn, and checks the verdict and the exit code. A test generates on one system and checks on another (a checkout through `autocrlf`), on Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T07-03 Overrides merged at every generation](req-t07-03-overrides-merged-at-every-generation.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T07-05 Line endings and encodings right on every platform](req-t07-05-line-endings-and-encodings-right-on-every-platform.md)
