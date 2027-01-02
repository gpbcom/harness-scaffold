🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🎯 [Vision and project](README.md) › 📜 D1 An engine library plus generated configuration

# 📜 D1 An engine library plus generated configuration

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

The source project's harness is code in the repository (`<project>_harness`), agents, skills, rules, workflows and hooks in `.claude/`. Harness-Scaffold must serve other projects with the same logic.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **Engine plus generated configuration** | The logic is written and tested once in an installable engine; each project holds only the thin files generated for it. Upgrades reach every project |
| Pure generator (copy-in) | Each project owns a full copy and can change anything, but every copy drifts and none gets the fixes |
| Pure library | Nothing to generate, but the AI coding tools need their files in the project or the user's folder, and teams cannot customise them |

## 🔑 Choice

The generic logic becomes an installable engine, and each project's thin files are generated from templates; the project the engine was extracted from then deletes `<project>_harness` and depends on the engine.

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- The engine is a product with its own releases and compatibility promises.
- Generated files must stay upgradable: [D15](../product/d15-managed-files-plus-overrides.md).
- The source project's migration is the last phase: [D26](d26-simpleerp-moves-onto-the-engine.md).

## 🔗 Related

[T1 Engine core](../../03-technical/t01-engine-core/README.md), [T7 Templates and managed files](../../03-technical/t07-templates-and-managed-files/README.md)

---

⬆️ [Up](README.md) · ➡️ [D2 Python, with rich and Typer](d2-python-with-rich-and-typer.md)
