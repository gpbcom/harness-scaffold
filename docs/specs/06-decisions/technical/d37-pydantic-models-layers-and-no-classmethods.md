🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › ⚙️ [Technical](README.md) › 📜 D37 Pydantic models in one models package, in layers, with no class methods

# 📜 D37 Pydantic models in one models package, in layers, with no class methods

**Status:** ✅ decided by the owner on 2026-12-04

## 🗺️ Context

[Q8](../../07-questions/q8-pydantic-in-the-engine.md) left open whether the engine's models are Pydantic models or standard-library dataclasses. The first runs of T0.06 and T0.07 wrote the `harness.yaml` models and the registry's entries as frozen dataclasses, beside the code that reads them, with class methods that build and validate them. Reviewing them, the owner asked for Pydantic models, located in a models module, inside the source project's layered architecture, and for no class methods.

## ⚖️ Options

- Where the models go: one package `src/hscaffold/model/` by domain then entity, as the source project's `erp_models`; a `models/` package inside each domain, as the source project's closed devops service; or the source project's `service`, `storage` and `models` layers inside each domain.
- How far "no class methods" goes: all of `src/`, with a convention test, or only the new code.
- What happens to the dataclass code already built: discarded and planned again, or kept and adapted.

## 🔑 Choice

The models are Pydantic models in one package, `src/hscaffold/model/<domain>/<entity>/`, with their enums and their model exceptions. The domain packages (`config/`, `registry/` and the others) keep only behaviour. The layers are `command` → the domains and modules → `model`: `model` imports only `hscaffold.model` and `hscaffold.core.exception`, and never logs. No method of `src/` is a class method.

## 🖋️ Decided by

The owner, on 2026-12-04, reviewing the first runs of T0.06 and T0.07: the models package, no class method anywhere in `src/` with a convention test, the dataclass code discarded and both tickets planned again, and these rules merged before they are.

## 🌱 Consequences

- Q8 is answered: Pydantic is a run-time dependency of the engine, and the rules of "Pydantic models" in `AGENT.md` apply as written. A validator is written without `@classmethod`, as in the project the engine was extracted from.
- Two convention tests: `no-classmethod` and `layer-imports`, which holds the layers of [D54](d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md). The entity-folder rule counts `model/<domain>/` as the feature folder, and the logging rules leave `model/` out.
- `HscaffoldCommand.main`, which the console script calls, becomes a static method, because nothing sits at module level.
- T0.06 and T0.07 are planned again: their models go in `model/config/` and `model/registry/`, and `config/` and `registry/` keep reading, writing and discovery.
- [📜 D54](d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md) names the layers between `command` and `model`, and gives `model/` the same folders as the code: `model/core/config/`, `model/extension/registry/`.

## 🔗 Related

[Q8](../../07-questions/q8-pydantic-in-the-engine.md), [the repository layout](../../03-technical/repository-layout.md), [REQ-T01-02](../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md), [REQ-T01-06](../../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md), [D36 The source project's runnables, generic base classes and boxed banners in the engine](d36-runnables-and-generic-base-classes.md)

---

⬅️ [D36 The source project's runnables, generic base classes and boxed banners in the engine](d36-runnables-and-generic-base-classes.md) · ⬆️ [Up](README.md) · ➡️ [D38 Data names in kebab-case, Python names in snake_case](d38-kebab-case-data-names.md)
