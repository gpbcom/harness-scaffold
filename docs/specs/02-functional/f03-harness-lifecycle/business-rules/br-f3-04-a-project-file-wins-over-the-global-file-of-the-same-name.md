🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F3-04 A project file wins over the global file of the same name

# 📏 BR-F3-04 A project file wins over the global file of the same name

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

When the same file name exists in the project scope and in the global scope, the project file is the one in force.

## 💭 Why

A team's repository must behave the same on every machine: a user's own global configuration may add agents and skills but must not change what the team decided ([D24](../../../06-decisions/product/d24-project-or-global-scope.md)). The risk table of P1 names it: a global file overriding a project file by mistake.

## 🔎 Examples

| Case | Result |
| --- | --- |
| `.claude/agents/reviewer.md` in the project and `~/.claude/agents/reviewer.md` globally | The project one is used |
| Only the global file exists | The global one is used |
| `~/.gemini/` and `.gemini/` both define a skill of the same name | The project one is used |
| Two different names | Both are available |

## 📍 Applies to

[UC-F3-03](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md), [UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md), [FL-F3-02](../../../02-functional/f03-harness-lifecycle/flows/fl-f3-02-install-the-harness-at-global-scope.md), [E-F3-03](../../../02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md).

## 🚧 Exceptions

None. How each AI coding tool itself merges the two folders is the adapter's contract: the contract tests check that the adapter writes files so that the project one wins (P1 risk table), and `doctor` reports each name present in both.

## 🎛️ Configurable

No.

## ❓ Open questions

None.

---

⬅️ [BR-F3-03 A hand-edited managed file fails the drift check and is never overwritten silently](br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md) · ⬆️ [Up](README.md) · ➡️ [BR-F3-05 What belongs to one repository never goes to the global scope](br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)
