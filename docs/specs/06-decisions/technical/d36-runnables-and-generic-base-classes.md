🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › ⚙️ [Technical](README.md) › 📜 D36 The source project's runnables, generic base classes and boxed banners in the engine

# 📜 D36 The source project's runnables, generic base classes and boxed banners in the engine

**Status:** ✅ decided by the owner on 2026-12-04

## 🗺️ Context

The engine's `AGENT.md` asks every class that runs to subclass `Runnable` or `AsyncRunnable`, created by a factory, but the engine had neither base class and the [repository layout](../../03-technical/repository-layout.md) had no folder for them. Reviewing T0.08, the owner also found method banners written as dashed lines, and loggers passed down from one class to the next, where the source project boxes its banners and lets each class make its own logger.

## ⚖️ Options

- Where the bases go: a package `src/hscaffold/core/runnable/`, a package named `lifecycle/` after the source project's `erp_lifecycle` (easily confused with `module/lifecycle/`), or inside `orchestrator/`.
- How a generic class is written: the `class Name[T]` syntax of Python 3.12, which raises the engine's floor from Python 3.11, or a module-level `TypeVar`, which the rule "nothing at module level" must then allow.

## 🔑 Choice

The bases are the source project's runnable system in `src/hscaffold/core/runnable/`, with a generic `RunnableFactory[RunnableT]` in `runnable/factory/`; similar logic is written once in a generic base class, with module-level type variables so that Python 3.11 stays supported; banners are boxed, and no logger is passed when a class is created.

## 🖋️ Decided by

The owner, on 2026-12-04, reviewing T0.08: the place, the timing (one pull request after T0.08, before T0.06 and T0.07) and the type variables at module level.

## 🌱 Consequences

- `BaseRunnable`, `Runnable` and `AsyncRunnable` hold the `initialize`, `run`, `close` and `execute` of the source project's `erp_lifecycle`. Every factory subclasses `RunnableFactory[RunnableT]` and names the runnable it builds.
- `AGENT.md` asks for a generic base class (`TypeVar`, `TypeVarTuple` or `ParamSpec`) wherever classes repeat the same logic over different types, and allows `NameT = TypeVar(...)` at module level.
- Two convention tests: `banner-shape` (the box of 28 `#`) and `logger-not-passed` (no logger given when a class is created in `src/`).
- T0.06 and T0.07 are planned again on these bases and on the exceptions of T0.08.

## 🔗 Related

[The repository layout](../../03-technical/repository-layout.md), [REQ-T01-06](../../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md), [D34 A bootstrap harness copied from the source project's](d34-bootstrap-harness-copied-from-simpleerp.md)

---

⬅️ [D35 AI tool settings and hooks are managed files, specified as T13](d35-ai-tool-settings-and-hooks-are-managed-files.md) · ⬆️ [Up](README.md) · ➡️ [D37 Pydantic models in one models package, in layers, with no class methods](d37-pydantic-models-layers-and-no-classmethods.md)
