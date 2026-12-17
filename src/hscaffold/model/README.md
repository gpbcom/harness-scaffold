# 🧱 `model/`

The engine's Pydantic models, by domain then entity (`model/config/`, `model/managed/`, `model/registry/`), with their enums and their model exceptions. They validate and raise, never log, and import only `hscaffold.model` and `hscaffold.core.exception`: the domains and modules above them read, write and act on them.

Specified in [D37](../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) and the [repository layout](../../../docs/specs/03-technical/repository-layout.md). Filled from T0.06, T0.07 and T1.01 of the [roadmap](../../../docs/specs/00-vision/roadmap/README.md) on.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)

## 🔭 Overview

`model/` holds the data the engine validates before anything acts on it: the configuration sections of `harness.yaml` (`model/config/`) the templates and the rendered files of the managed files (`model/managed/`), and the description of the packs and adapters the registry finds (`model/registry/`). Each entity has its own folder, with its file, its enums in `enums.py` and its exceptions in `exception/`.

It applies [D37](../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md): Pydantic models rather than dataclasses, no class methods in `src/`, and layers that only point downwards. It is laid out as in the [repository layout](../../../docs/specs/03-technical/repository-layout.md).

## 💼 Business logic

- **A bad configuration is refused before it is used.** Each section of the configuration validates its own fields and raises a named error, so a mistake in a company's settings is reported with its field, not discovered later in a command.
- **A pack or an adapter is described the same way for everyone.** `RegistryEntry` and `RegistryContract` hold what the registry needs to find a first-party or third-party pack and to check that it speaks the interface of its kind ([REQ-T01-05](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [I-T01-03](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)).
- **A template and its output are described before they are rendered.** `Template` holds the id, the version and the path of a template, and `RenderedFile` holds the id, the version and the text of a file the engine has written, so that a refused id, version or text is named before anything is written ([REQ-T07-01](../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)).
- **The four kinds of plug-in** (`RegistryKind`: language pack, Git host, project management tool, AI tool) are the same names everywhere the engine speaks of them, as [D3](../../../docs/specs/06-decisions/product/d3-language-packs.md) sets out for language packs.

## ⚙️ How it works

```mermaid
flowchart LR
    Config[config] --> Models[hscaffold.model]
    Managed[managed] --> Models
    Registry[registry] --> Models
    Models --> Exceptions[hscaffold.core.exception]
```

The models do not depend on the code that uses them. Every model:

1. **Validates each field** in a `@field_validator` (mode `before`) that raises its own model exception, named `SE<Model><Field>` or `SEInvalid<Model>Exception` for the base.
2. **Checks rules across fields** in a `@model_validator`, where one is needed.
3. **Never logs.** It raises, and the caller logs at `ERROR` just before it raises.

Within `managed/`:

- [`Template`](core/file/template/template.py) in `template/` describes one template: its id, its version and its path. Its exceptions are in `template/exception/`.
- [`RenderedFile`](engine/managed/rendered/file/file.py) in `rendered/file/` describes one rendered file: its template id, its template version and its text. Its exceptions are in `rendered/file/exception/`.

Within `registry/`:

- [`RegistryKind`](extension/registry/enums.py) in `enums.py` is the `StrEnum` of the four kinds. Its `group` property gives the entry-point group, `hscaffold.` followed by the value with its hyphens turned into underscores and an `s`, as in `hscaffold.language_packs`: the packaging standard allows only identifiers separated by dots in a group (D38).
- [`RegistryEntry`](extension/registry/entry/entry.py) describes one installed entry point: its kind, name, target, distribution and the interface version its class speaks, once described. Its exceptions are in `entry/exception/`.
- [`RegistryContract`](extension/registry/contract/contract.py) holds the interface versions and operations a kind requires. Its interface versions default to `"1"` (Proposed). Its exceptions are in `contract/exception/`.

## 🕸️ Code graph

![Code graph of the models](.graphify/graph.svg)

Each node is a class or a function, coloured by its community. A solid edge is a call or an import; a dashed edge is a weaker link. The largest nodes are the most connected ones (see [`GRAPH_REPORT.md`](.graphify/GRAPH_REPORT.md) for the communities and the god nodes). Redraw it with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model` after any change to this folder's code.

## 📁 Structure

```text
model/
├── .graphify/           # the code graph and its report
├── __init__.py
├── core/                # the models of the foundations
│   ├── config/          # the configuration sections, one folder per section
│   │   ├── ai/
│   │   │   └── tool/    # AiToolConfig
│   │   ├── git/         # GitConfig and its enums
│   │   ├── harness/
│   │   │   └── config/  # the harness configuration, with its exceptions
│   │   ├── module/      # ModulesConfig
│   │   ├── pm/          # ProjectManagementConfig and its enums
│   │   └── project/     # ProjectConfig
│   └── file/template/   # Template and its exceptions
├── engine/managed/      # the managed files' models
│   └── rendered/
│       └── file/        # RenderedFile and its exceptions
└── extension/registry/  # the registry's models
    ├── enums.py         # RegistryKind
    ├── contract/        # RegistryContract and its exceptions
    └── entry/           # RegistryEntry and its exceptions
```

The exceptions of each entity are grouped in its `exception/` folder, and re-exported by its `__init__.py`.
