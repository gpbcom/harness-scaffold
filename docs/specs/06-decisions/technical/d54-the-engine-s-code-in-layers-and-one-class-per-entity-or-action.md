🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › ⚙️ [Technical](README.md) › 📜 D54 The engine's code in layers, and one class per entity or action

# 📜 D54 The engine's code in layers, and one class per entity or action

**Status:** ✅ decided by the owner on 2026-12-17

## 🗺️ Context

`src/hscaffold/` had grown to 15 folders side by side, from the command line to the Git calls, and nothing in its tree said which one uses which. Two dependencies went the wrong way: the AI adapters used a class of the rules module, and the Git adapters and the registry ran Git through the orchestrator. Many entities were spread over several small classes, a reader in one file and a writer in another. The owner asked, on 2026-12-17, for a deeper tree for the whole project, and for the files that touch one entity or one action to become one class in one file.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **Layers at the top, the features inside them, and the same folders in `model/` and `tests/`** | The tree says who may use whom, and a test can hold it. Every import changes once |
| Keep the folders side by side, and only merge the small classes | Nothing moves, but the tree stays flat and a dependency can still go the wrong way |
| One folder per feature, each with its own models, adapters and commands | Each feature stands alone, but what the features share has no place, and D37's single models package is given up |

## 🔑 Choice

**The layers.** `src/hscaffold/` holds `command/`, `module/`, `engine/`, `extension/`, `core/` and `model/`, then `conf/` for the engine's own data:

- `core/` holds the foundations: `config`, `credential`, `exception`, `file`, `git`, `runnable` and `terminal`.
- `extension/` holds what can be plugged in: `adapter`, `catalog`, `pack` and `registry`.
- `engine/` holds what runs and writes: `managed` and `orchestrator`.
- `module/` holds the features, and `command/` the command line.
- `model/` and `tests/` have the same folders as the code they describe or test.

**Each layer uses only the ones below it:** `command` → `module` → `engine` → `extension` → `core` → `model`. `model/` keeps its one exception of [D37](d37-pydantic-models-layers-and-no-classmethods.md): it may use the root exceptions, in `core/exception/`.

**One class per entity or action.** The files that read, check or write the same thing become one class in one file. These stay apart: a factory and its runnable, a base class and the classes built on it, and an adapter and its client. A merged class that becomes hard to read is left split.

## 🖋️ Decided by

The owner, on 2026-12-17, approving the layout, its merges and its order of work.

## 🌱 Consequences

- The work is done in five steps, one pull request each: the move alone, the merges in `core/` and `engine/`, the ones in `extension/` with one HTTP client under the adapters, the ones in `module/` and `command/`, then the convention test of the layers.
- **A test holds the layers**, the `layer-imports` rule of `tests/convention/`: it refuses an import from a layer to one above it, in any form and inside a function too, and a Python file beside the layers.
- Some classes stay apart, as one class would have made a circular import or been hard to read: `RuleEnforcement` and `EnforcementRegistryFile`, `FileLock` and `IdAllocationLock`, `ThreeWayMerge` and `MergeBaseFolder`, `CreditCheck` and `CreditLedger`.
- The exceptions of the models keep their own `exception/` folder for now.
- A third-party pack or adapter imports `hscaffold.extension.pack` and `hscaffold.extension.adapter`, no longer `hscaffold.pack` and `hscaffold.adapter`. The entry points keep their names.
- The [repository layout](../../03-technical/repository-layout.md) shows the new tree. The pages of the finished tickets keep the paths of their time.
- It rules out an import from a layer to one above it, and a new folder at the top of `src/hscaffold/`.

## 🔗 Related

[D21 Own rules are the source project's AGENT.md](../vision/d21-own-rules-are-simpleerp-s-agent-md.md), [D36 The source project's runnables, generic base classes and boxed banners in the engine](d36-runnables-and-generic-base-classes.md), [D37 Pydantic models in one models package, in layers, with no class methods](d37-pydantic-models-layers-and-no-classmethods.md), [the repository layout](../../03-technical/repository-layout.md)

---

⬅️ [D43 Workflows as provider-neutral data](d43-workflows-as-provider-neutral-data.md) · ⬆️ [Up](README.md)
