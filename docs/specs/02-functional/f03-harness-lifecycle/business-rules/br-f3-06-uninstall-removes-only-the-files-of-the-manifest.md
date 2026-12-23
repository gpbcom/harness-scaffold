🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F3-06 Uninstall removes only the files of the manifest

# 📏 BR-F3-06 Uninstall removes only the files of the manifest

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

`hscaffold uninstall` removes exactly the files of the manifest of the scope it is given, and leaves every other file and the other scope untouched.

## 💭 Why

A removal must never take a file the team or the tool's user wrote, and [D24](../../../06-decisions/product/d24-project-or-global-scope.md) says `uninstall` acts on the scope it is given.

## 🔎 Examples

| Case | Result |
| --- | --- |
| `uninstall --scope project`, a file of the manifest | Removed |
| A file in `.claude/` that is not in the manifest | Kept, and its folder is kept |
| `uninstall --scope global` | The project's files are untouched |
| A manifest entry outside the scope's root | Refused and the command stops (Proposed) |
| `uninstall` with no scope | Refused: the scope is required |
| Run twice | The second run does nothing |

## 📍 Applies to

[UC-F3-06](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md), [UC-F3-07](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md), [E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md), [E-F3-03](../../../02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md).

## 🚧 Exceptions

None.

## 🎛️ Configurable

No. Only the overrides folder has an option to be removed too (Proposed `--purge-overrides`).

## ❓ Open questions

None.

---

⬅️ [BR-F3-05 What belongs to one repository never goes to the global scope](br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md) · ⬆️ [Up](README.md) · ➡️ [BR-F3-07 An upgrade shows its changes before it writes](br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md)
