🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F3-03 A hand-edited managed file fails the drift check and is never overwritten silently

# 📏 BR-F3-03 A hand-edited managed file fails the drift check and is never overwritten silently

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A managed file whose hash differs from the manifest's fails the drift check, and no command overwrites or deletes it silently: it is listed, then replaced only when the person confirms that file.

## 💭 Why

[D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md) makes generated files the tool's, and requires a check that fails CI when one was edited by hand, so that the edit moves to an override and an upgrade is safe. The same edit must not be lost without a warning.

## 🔎 Examples

| Case | Result |
| --- | --- |
| A managed file edited by hand | The drift check lists it and exits with `1` |
| Only a file of the overrides folder changed | No drift |
| A file differs only by CRLF against LF | No drift ([REQ-T07-05](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)) |
| `upgrade --yes` meets a drifted file | The file is skipped, named, and the exit code is `1` |
| `upgrade` meets a drifted file, the person confirms it | A backup copy is saved (Proposed), then the file is rewritten |
| A managed file is missing | Reported as missing, restored by `upgrade` |

## 📍 Applies to

[UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-04](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), [UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md), [UC-F3-06](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md), [E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md).

## 🚧 Exceptions

None for the check. The person may accept the loss of one file's edit by confirming it.

## 🎛️ Configurable

No. A project may choose where the check runs (CI, a pre-commit hook), not whether it detects drift.

## ❓ Open questions

None.

---

⬅️ [BR-F3-02 An override is never overwritten](br-f3-02-an-override-is-never-overwritten.md) · ⬆️ [Up](README.md) · ➡️ [BR-F3-04 A project file wins over the global file of the same name](br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)
