🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F3-01 A managed file belongs to the tool

# 📏 BR-F3-01 A managed file belongs to the tool

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A file listed in a scope's manifest belongs to the tool: `upgrade` rewrites it, and no file outside the manifest is ever rewritten or removed by the tool.

## 💭 Why

The tool can promise "the upgrade never loses your changes" ([D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md)) only if it knows exactly which files it owns. The manifest is that list, with each file's hash (T7).

## 🔎 Examples

| Case | Result |
| --- | --- |
| `.claude/agents/planner.md` is in the manifest, the template changed | `upgrade` rewrites it, after the preview |
| `.claude/agents/my-agent.md` was written by the team and is not in the manifest | `upgrade`, `uninstall` and the drift check ignore it |
| A file at global scope has the same name as a template but is not in the global manifest | Reported as a conflict, not overwritten |
| A file is removed from the manifest by the team (Proposed: `hscaffold unmanage <path>`) | It becomes the team's file |

## 📍 Applies to

[UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-03](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md), [UC-F3-06](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md), [UC-F3-07](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md), [E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md).

## 🚧 Exceptions

None. A file the tool wrote before the manifest existed is managed once the first generation lists it.

## 🎛️ Configurable

No. A team customises a managed file through an override, not by changing who owns it.

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [BR-F3-02 An override is never overwritten](br-f3-02-an-override-is-never-overwritten.md)
