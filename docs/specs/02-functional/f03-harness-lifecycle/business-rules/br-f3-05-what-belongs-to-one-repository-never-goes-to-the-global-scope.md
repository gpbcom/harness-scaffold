🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F3-05 What belongs to one repository never goes to the global scope

# 📏 BR-F3-05 What belongs to one repository never goes to the global scope

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

What only makes sense in one repository is always installed in the project, whatever scope the AI coding tool is set to: the specifications, the rule index and its enforcement file, the hooks that call the repository's scripts, and the CI files.

## 💭 Why

The owner's decision ([D24](../../../06-decisions/product/d24-project-or-global-scope.md)): a global file serves every project of a user, so a file that names one repository's rules, scripts or pipeline would be wrong in the others. In SimpleERP's harness these are `.claude/rules/`, `enforcement.json`, `.claude/hooks/` and `.github/workflows/`.

## 🔎 Examples

| File | Global allowed |
| --- | --- |
| Agent instructions (planner, reviewer...) | Yes |
| Skills | Yes |
| Generic instructions (the file read by every session) | Yes, with no project rules in it (Proposed) |
| Rule index and `enforcement.json` | No |
| Hooks that call a repository script | No |
| CI pipeline files, the specifications folder | No |
| `harness.yaml` and the manifest of the project | No |

## 📍 Applies to

[UC-F3-03](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md), [UC-F3-06](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md), [FL-F3-02](../../../02-functional/f03-harness-lifecycle/flows/fl-f3-02-install-the-harness-at-global-scope.md), [E-F3-03](../../../02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md).

## 🚧 Exceptions

None. Each adapter lists, per kind of file, whether it may go global ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)); a kind not listed stays in the project.

## 🎛️ Configurable

No: a team may keep more in the project, not less.

## ❓ Open questions

- [❓ Q10 Hooks on Windows](../../../07-questions/q10-hooks-on-windows.md): hooks that call `hscaffold hook <name>` (Proposed) hold no repository path and could be global; until the owner decides, they stay in the project.

---

⬅️ [BR-F3-04 A project file wins over the global file of the same name](br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md) · ⬆️ [Up](README.md) · ➡️ [BR-F3-06 Uninstall removes only the files of the manifest](br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md)
