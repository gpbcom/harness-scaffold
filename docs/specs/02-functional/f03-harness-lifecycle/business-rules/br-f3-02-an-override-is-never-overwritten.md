🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F3-02 An override is never overwritten

# 📏 BR-F3-02 An override is never overwritten

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

An override is never overwritten, removed or rewritten by a generation, an upgrade or an uninstall, unless the person asks for it by name.

## 💭 Why

The overrides folder holds the team's work. [D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md) gives teams one safe place to customise, and an upgrade that touches it would bring back the merge conflicts the decision avoided.

## 🔎 Examples

| Case | Result |
| --- | --- |
| `hscaffold upgrade` with a newer template and an override for the file | The merged file is rewritten, the override file is unchanged |
| `hscaffold uninstall --scope project` | The overrides folder is kept |
| `hscaffold uninstall --purge-overrides` (Proposed) | The overrides folder is removed after the person confirms |
| An override whose target is no longer generated | Kept and listed as an orphan, never deleted |

## 📍 Applies to

[UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md), [UC-F3-06](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md), [E-F3-02](../../../02-functional/f03-harness-lifecycle/data/e-f3-02-override.md).

## 🚧 Exceptions

The person may delete an override file by hand. Only the explicit purge option of the uninstall removes the folder by command.

## 🎛️ Configurable

The folder's location (Proposed: `project.overrides-dir` in `harness.yaml`). Whether an override survives cannot be changed.

## ❓ Open questions

None.

---

⬅️ [BR-F3-01 A managed file belongs to the tool](br-f3-01-a-managed-file-belongs-to-the-tool.md) · ⬆️ [Up](README.md) · ➡️ [BR-F3-03 A hand-edited managed file fails the drift check and is never overwritten silently](br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)
