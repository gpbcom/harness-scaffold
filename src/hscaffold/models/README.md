# 🧱 `models/`

The engine's Pydantic models, by domain then entity (`models/config/`, `models/managed/`, `models/registry/`), with their enums and their model exceptions. They validate and raise, never log, and import only `hscaffold.models` and `hscaffold.exceptions`: the domains and modules above them read, write and act on them.

Specified in [D37](../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) and the [repository layout](../../../docs/specs/03-technical/repository-layout.md). Filled from T0.06, T0.07 and T1.01 of the [roadmap](../../../docs/specs/00-vision/roadmap/README.md) on.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)

## 🔭 Overview

`models/` holds the data the engine validates before anything acts on it: the configuration sections of `harness.yaml` (`models/config/`) the templates and the rendered files of the managed files (`models/managed/`), and the description of the packs and adapters the registry finds (`models/registry/`). Each entity has its own folder, with its file, its enums in `enums.py` and its exceptions in `exceptions/`.

It applies [D37](../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md): Pydantic models rather than dataclasses, no class methods in `src/`, and layers that only point downwards. It is laid out as in the [repository layout](../../../docs/specs/03-technical/repository-layout.md).

## 💼 Business logic

- **A bad configuration is refused before it is used.** Each section of the configuration validates its own fields and raises a named error, so a mistake in a company's settings is reported with its field, not discovered later in a command.
- **A pack or an adapter is described the same way for everyone.** `RegistryEntry` and `RegistryContract` hold what the registry needs to find a first-party or third-party pack and to check that it speaks the interface of its kind ([REQ-T01-05](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [I-T01-03](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)).
- **A template and its output are described before they are rendered.** `Template` holds the id, the version and the path of a template, and `RenderedFile` holds the id, the version and the text of a file the engine has written, so that a refused id, version or text is named before anything is written ([REQ-T07-01](../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)).
- **The four kinds of plug-in** (`RegistryKind`: language pack, Git host, project management tool, AI tool) are the same names everywhere the engine speaks of them, as [D3](../../../docs/specs/06-decisions/product/d3-language-packs.md) sets out for language packs.

## ⚙️ How it works

```mermaid
flowchart LR
    Config[config] --> Models[hscaffold.models]
    Managed[managed] --> Models
    Registry[registry] --> Models
    Models --> Exceptions[hscaffold.exceptions]
```

The models do not depend on the code that uses them. Every model:

1. **Validates each field** in a `@field_validator` (mode `before`) that raises its own model exception, named `SE<Model><Field>` or `SEInvalid<Model>Exception` for the base.
2. **Checks rules across fields** in a `@model_validator`, where one is needed.
3. **Never logs.** It raises, and the caller logs at `ERROR` just before it raises.

Within `managed/`:

- [`Template`](managed/templates/template.py) in `templates/` describes one template: its id, its version and its path. Its exceptions are in `templates/exceptions/`.
- [`RenderedFile`](managed/rendered_files/rendered_file.py) in `rendered_files/` describes one rendered file: its template id, its template version and its text. Its exceptions are in `rendered_files/exceptions/`.

Within `registry/`:

- [`RegistryKind`](registry/enums.py) in `enums.py` is the `StrEnum` of the four kinds. Its `group` property gives the entry-point group, `hscaffold.` followed by the value with its hyphens turned into underscores and an `s`, as in `hscaffold.language_packs`: the packaging standard allows only identifiers separated by dots in a group (D38).
- [`RegistryEntry`](registry/entries/entry.py) describes one installed entry point: its kind, name, target, distribution and the interface version its class speaks, once described. Its exceptions are in `entries/exceptions/`.
- [`RegistryContract`](registry/contracts/contract.py) holds the interface versions and operations a kind requires. Its interface versions default to `"1"` (Proposed). Its exceptions are in `contracts/exceptions/`.

## 🕸️ Code graph

![Code graph of the models](.graphify/graph.svg)

Each node is a class or a function, coloured by its community. A solid edge is a call or an import; a dashed edge is a weaker link. The largest nodes are the most connected ones (see [`GRAPH_REPORT.md`](.graphify/GRAPH_REPORT.md) for the communities and the god nodes). Redraw it with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models` after any change to this folder's code.

## 📁 Structure

```text
models/
├── __init__.py
├── config/                  # the configuration sections, one folder per section
│   ├── ai_tools/            # AiToolConfig
│   ├── git/                 # GitConfig and its enums
│   ├── harness_config/      # the harness configuration, with its exceptions
│   ├── modules/             # ModulesConfig
│   ├── project/             # ProjectConfig
│   └── project_management/  # ProjectManagementConfig and its enums
├── managed/                 # the managed files' models
│   ├── rendered_files/      # RenderedFile and its exceptions
│   └── templates/           # Template and its exceptions
├── registry/                # the registry's models
│   ├── enums.py             # RegistryKind
│   ├── contracts/           # RegistryContract and its exceptions
│   └── entries/             # RegistryEntry and its exceptions
└── .graphify/               # the code graph and its report
```

The exceptions of each entity are grouped in its `exceptions/` folder, and re-exported by its `__init__.py`.
