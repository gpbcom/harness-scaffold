# 🧭 `registry/`

**Finds the language packs and adapters installed beside the engine**, through their Python entry points, first-party and third-party alike, and loads only the one a command asks for.

> [!NOTE]
> **Status:** the scanner, the contract check and the lookup are built, with their tests. No first-party pack or adapter declares an entry point yet: they come with P1 (language packs) and P2 (adapters). The kind names, the entry-point groups, the error names, the interface version `"1"` and the under-1-second target are **Proposed** in the specifications, not yet settled.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The engine does not know its packs or adapters in advance. A language pack (for example Python or TypeScript, as [D3](../../../docs/specs/06-decisions/product/d3-language-packs.md) defines them) or an adapter (a Git host, a project management tool, an AI tool) is a Python package that **declares** itself in its `pyproject.toml` under an entry-point group. The registry reads those declarations, checks that each class speaks the interface its kind requires, and hands the class to the command that asked for it.

The registry is the same for first-party and third-party packages. A package written for one project, or published by someone else, goes through the same path as the packs the engine ships.

It delivers:

- [REQ-T01-05](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md): packs and adapters are found through a registry, third-party ones included.
- [I-T01-03](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md): the registry of packs and adapters.

It applies [D3](../../../docs/specs/06-decisions/product/d3-language-packs.md) (language packs), and it lives in the layer of the [repository layout](../../../docs/specs/03-technical/repository-layout.md). Its models are in [`models/registry/`](../models/README.md), with the [D37](../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) rules that apply to every model.

## 💼 Business logic

- **A team can add a pack without changing the engine.** A pack installed with `pip` or `uv` is found by the next command, with nothing to register by hand. This is what makes the engine extensible ([REQ-T01-05](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
- **Four kinds of plug-in, each with its own group** (Proposed in [I-T01-03](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)):

  | Kind (`RegistryKind`) | Entry-point group | Holds |
  | --- | --- | --- |
  | `language-pack` | `hscaffold.language_packs` | Language packs |
  | `git-host` | `hscaffold.git_hosts` | Git host adapters |
  | `pm-tool` | `hscaffold.pm_tools` | Project management tool adapters |
  | `ai-tool` | `hscaffold.ai_tools` | AI tool adapters |

- **A name is unique per kind.** Two installed packages that declare the same name for one kind are refused, rather than one silently replacing the other.
- **A broken package never affects the others.** A package that fails to import, or whose class does not match its contract, is reported on its own, and the other names keep working.
- **An unknown name is a usage error**, reported with exit code 2, so that a mistyped name in a configuration file is easy to spot.

## ⚙️ How it works

```mermaid
flowchart LR
    Caller[Command or module] --> Registry[Registry]
    Registry --> Scanner[EntryPointScanner]
    Registry --> Verifier[ContractVerifier]
    Scanner --> Entry[RegistryEntry]
    Scanner --> Kind[RegistryKind]
    Verifier --> Contract[RegistryContract]
    Verifier --> Entry
    Registry --> Errors[SERegistryError family]
```

The steps, in the order they run:

1. **Scan.** [`EntryPointScanner.scan`](entry_point_scanner.py) reads the installed distributions (on `sys.path` by default, or on the folders it is given) and keeps the entry points of one kind's group. Each becomes a [`RegistryEntry`](../models/registry/entries/entry.py). A name declared twice for one kind raises `SERegistryDuplicateNameError`.
2. **Lazy loading.** The scanner never calls `EntryPoint.load`: **listing imports nothing**. A package's module is imported only when its class is asked for, so a slow or broken package costs nothing to list.
3. **Find.** [`Registry`](registry.py) looks the name up for the kind. An absent name raises `SERegistryUnknownNameError` (exit code 2).
4. **Import.** `Registry` loads the target. An import failure raises `SERegistryImportError`, and a target that is not a class raises `SERegistryContractError`.
5. **Check the contract.** [`ContractVerifier.verify`](contract_verifier.py) reads the implementation's `INTERFACE_VERSION` (a `str`, Proposed as `"1"`). The engine must speak that version, and every operation the kind's [`RegistryContract`](../models/registry/contracts/contract.py) lists must be present and callable. Otherwise it raises `SERegistryContractError`. **A class that fails is refused whole, never half loaded.**
6. **Return.** `Registry.get` returns the class, `Registry.describe` the entry with its interface version, and `Registry.check` the version alone. `Registry.reload` reads the entry points again, for a package installed while the engine runs.

The errors share one family, rooted at `SERegistryError`, which is an `SEError` ([`exceptions/registry_errors.py`](exceptions/registry_errors.py)):

| Error | Raised when | Exit code |
| --- | --- | --- |
| `SERegistryDuplicateNameError` | Two packages declare one name for one kind | 1 |
| `SERegistryImportError` | A target fails to import | 1 |
| `SERegistryContractError` | The version is absent or not spoken, or an operation is missing | 1 |
| `SERegistryUnknownNameError` | No package installed the name for the kind | 2 |

### Adding a pack or an adapter

A package declares its entry point in its `pyproject.toml`, and the same declaration serves a first-party pack and a third-party one:

```toml
[project.entry-points."hscaffold.language_packs"]
go = "hscaffold_go.pack:GoPack"
```

The class declares the interface version it speaks:

```python
class GoPack:
    INTERFACE_VERSION = "1"
```

Installed beside the engine, the package is found by the next command, with no change to the engine.

> [!NOTE]
> Performance: listing the packs and adapters must stay under 1 second ([NFR-PERF-01](../../../docs/specs/05-non-functional/performance.md)). This target is Proposed, and the lazy loading above is what keeps it.

The engine holds no list of the names of packs and adapters: [NFR-MAINT-02](../../../docs/specs/05-non-functional/maintainability.md) requires it, and [`tests/registry/test_name_list.py`](../../../tests/registry/test_name_list.py) checks it.

## 🕸️ Code graph

![Code graph of the registry](.graphify/graph.svg)

Each node is a class or a function, coloured by its community. A solid edge is a call or an import; a dashed edge is a weaker link. The largest nodes are the most connected ones (see [`GRAPH_REPORT.md`](.graphify/GRAPH_REPORT.md) for the communities and the god nodes). Redraw it with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/registry` after any change to this folder's code.

## 📁 Structure

```text
registry/
├── __init__.py              # the package
├── entry_point_scanner.py   # EntryPointScanner: reads the entry points of one kind's group, imports nothing
├── contract_verifier.py     # ContractVerifier: checks INTERFACE_VERSION and the operations of the contract
├── registry.py              # Registry: names, get, describe, check and reload
├── exceptions/              # the SERegistryError family, one grouped file
│   ├── __init__.py          # re-exports every error
│   └── registry_errors.py   # SERegistryError and its four subclasses
└── .graphify/               # the code graph and its report
```

The models the layer reads and returns are in [`models/registry/`](../models/registry/): `RegistryKind` in `enums.py`, `RegistryEntry` in `entries/`, `RegistryContract` in `contracts/`, each with its model exceptions.

## ✅ Testing

The tests are in [`tests/registry/`](../../../tests/registry/). They do not mock the installed packages: a throw-away package is written as a `*.dist-info` folder on a temporary `sys.path`, with its entry points and its module, so the scanner and the loader read the same files that a real installation writes (`throw_away_package.py`). Run them with:

```bash
uv run pytest tests/registry -n 2
```

## 📖 Related documentation

- [t01-engine-core](../../../docs/specs/03-technical/t01-engine-core/README.md): the technical capability this layer belongs to.
- [D3, language packs](../../../docs/specs/06-decisions/product/d3-language-packs.md) and [D36, runnables and generic base classes](../../../docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md).
- [D37, Pydantic models, layers and no class methods](../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).
- [Repository layout](../../../docs/specs/03-technical/repository-layout.md).

---

<p align="center">Part of <a href="../../../README.md">Harness-Scaffold</a>.</p>
