🏠 [Harness-Scaffold specifications](../README.md) › ❓ [Questions](README.md) › ❓ Q8 Pydantic in the engine

# ❓ Q8 Pydantic in the engine

**Status:** ❓ open

## Question

May the engine use Pydantic for its models, as SimpleERP's product code does, rather than the standard library only, as `erp_harness` does?

## Why it matters

`harness.yaml` and the adapters' data need validation with clear errors; `erp_harness` avoided dependencies, but the engine is an installed product.

## Options

- **Pydantic (Proposed):** validation and clear errors for `harness.yaml`, the manifests and the contracts.
- Standard library and `yaml` only, as `erp_harness`.

## Owner

The owner of Harness-Scaffold.

## Answer

Open.

---

⬅️ [Q7 Several language packs in one project](q7-several-language-packs-in-one-project.md) · ⬆️ [Up](README.md) · ➡️ [Q9 Cursor's headless runs](q9-cursor-headless-runs.md)
