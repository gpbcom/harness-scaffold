🏠 [Harness-Scaffold specifications](../README.md) › ❓ [Questions](README.md) › ❓ Q8 Pydantic in the engine

# ❓ Q8 Pydantic in the engine

**Status:** ✅ answered on 2026-12-04

## ❓ Question

May the engine use Pydantic for its models, as the source project's product code does, rather than the standard library only, as `<project>_harness` does?

## 💭 Why it matters

`harness.yaml` and the adapters' data need validation with clear errors; `<project>_harness` avoided dependencies, but the engine is an installed product.

## ⚖️ Options

- **Pydantic (Proposed):** validation and clear errors for `harness.yaml`, the manifests and the contracts.
- Standard library and `yaml` only, as `<project>_harness`.

## 🖋️ Owner

The owner of Harness-Scaffold.

## 🔑 Answer

The owner answered on 2026-12-04: "Use Pydantic instead of Python dataclasses. Locate them in a model module and KEEP the layered architechure." The engine's models are Pydantic models in `src/hscaffold/model/`, with no class methods ([D37](../06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)).

---

⬅️ [Q7 Several language packs in one project](q7-several-language-packs-in-one-project.md) · ⬆️ [Up](README.md) · ➡️ [Q9 Cursor's headless runs](q9-cursor-headless-runs.md)
