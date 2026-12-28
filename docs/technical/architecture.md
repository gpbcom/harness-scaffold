# Architecture

Harness-Scaffold is one installable package, `hscaffold`, whose code is in `src/hscaffold/`. The engine writes the
ticket harness of a project, and everything that varies between projects is plugged into it: a **language pack** says
how a language is checked, an **adapter** talks to one service (a Git host, a project-management tool or an AI coding
tool), and the **managed files** are the harness files the engine renders and keeps in step with its templates. The
**orchestrator** runs the agents of a ticket in their own worktrees, and the **registry** finds the packs and the
adapters, first-party or third-party, through entry points.

The specification of the engine is in [T01 Engine core](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t01-engine-core/README.md), and the
layout of the repository is in [Repository layout](layout.md).

## Overview

```mermaid
flowchart TB
    Person[Person or CI] --> Command[command: Typer commands]
    Command --> Module[module: the features]
    Module --> Engine[engine: managed files and orchestrator]
    Module --> Extension[extension: registry, packs and adapters]
    Engine --> Extension
    Extension --> Core[core: config, files, Git, runnables, terminal]
    Engine --> Core
    Core --> Model[model: Pydantic models, enums and exceptions]
    Extension --> Model
    Engine --> Model
    Module --> Model
    Registry[extension/registry] -->|finds through entry points| Packs[language packs]
    Registry -->|finds through entry points| Adapters[git-host, pm-tool and ai-tool adapters]
    Engine -->|renders| Managed[managed files]
    Engine -->|runs agents in| Orchestrator[orchestrator runs and worktrees]
```

## The six layers

The code is in six layers (D54, [decision](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)).
Each layer uses only the layers below it, and no folder sits beside them:

| Layer | Holds | May use |
| --- | --- | --- |
| `command` | The Typer commands of the `hscaffold` console script. A command class holds no logic: it calls a module | every layer below it |
| `module` | The features, one folder each (`setup`, `adoption`, `lifecycle`, `spec`, `ticket`, `board`, `rule`, `qa`) | every layer below it |
| `engine` | What runs and writes: `managed/` (templates, rendering, manifest, overrides, drift) and `orchestrator/` (runs, worktrees, hand-offs, limits) | every layer below it |
| `extension` | What can be plugged in: `registry/`, `catalog/`, `pack/` and `adapter/` | every layer below it |
| `core` | The foundations: `config/`, `credential/`, `exception/`, `file/`, `git/`, `runnable/` and `terminal/` | `model` only |
| `model` | The Pydantic models, their enums and their exceptions, in the same folders as the code that uses them | `core/exception` only |

The `layer-imports` rule of the convention tests holds the layers: a layer never imports one above it. The `model` layer
never logs and never holds a class method (D37, [decision](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)).

## Packs and adapters

A **pack** is a language pack: it reads a project, renders its templates and reports its checks. A pack lives in
`extension/pack/<name>/`, such as `src/hscaffold/extension/pack/python/`. An **adapter** talks to one service and lives
in `extension/adapter/<kind>/<name>/`, grouped by the kind of service: `git/` for the Git hosts, `pm/` for the
project-management tools and `ai/` for the AI coding tools. A pack or an adapter imports the engine's interfaces, never
another pack or adapter.

Each kind has one interface that its implementations satisfy:

- [language packs](interfaces/language-pack.md), the interface of a language pack;
- [Git host adapters](interfaces/git-host.md), for a Git host such as GitHub or GitLab;
- [project-management adapters](interfaces/pm-tool.md), for a board or an issue tracker;
- [AI tool adapters](interfaces/ai-tool.md), for an AI coding tool that reads the harness files.

To write one, follow the guides: [how to write a language pack](guides/pack.md) and [how to write an adapter](guides/adapter.md).

## The registry

The registry (`extension/registry/`, class `Registry` of `src/hscaffold/extension/registry/registry.py`) finds the packs
and the adapters without a list of them in the code. Each package declares its classes in the entry-point groups of
its `pyproject.toml`, and the registry reads the groups of each kind. The kinds are the values of
`RegistryKind` (`src/hscaffold/model/extension/registry/enums.py`):

| Kind | Value | Entry-point group |
| --- | --- | --- |
| `RegistryKind.LANGUAGE_PACK` | `language-pack` | `hscaffold.language_packs` |
| `RegistryKind.GIT_HOST` | `git-host` | `hscaffold.git_hosts` |
| `RegistryKind.PM_TOOL` | `pm-tool` | `hscaffold.pm_tools` |
| `RegistryKind.AI_TOOL` | `ai-tool` | `hscaffold.ai_tools` |

The first-party packs and adapters register through the same groups as a third-party package does, so the plugin
interface is proven on them ([REQ-T01-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
For example, the first-party Python pack is declared in `pyproject.toml` as:

```toml
[project.entry-points."hscaffold.language_packs"]
python = "hscaffold.extension.pack.python.python:PythonPack"
```

The registry imports a target only when it is asked for it, and a class that fails its contract is refused whole. A
package that fails to load never affects another name.

## Managed files and the orchestrator

The **managed files** are the harness files of a project, rendered from the templates in `conf/templates/<owner>/` and
recorded in a manifest. `engine/managed/` renders them, keeps the manifest, applies the overrides a person has written
and reports the drift between a managed file and its template.

The **orchestrator** (`engine/orchestrator/`) runs the agents of a ticket. Each run has its own worktree
(`engine/orchestrator/worktree/`), hands its changes back as a patch, and is held to the limits of
`engine/orchestrator/limit/`. Each agent run is a runnable of `core/runnable/`: it acquires what it needs, does its work
and releases everything, and a runnable is built only through its factory.

## Code conventions

The engine's code follows the root `AGENT.md`, as [coding rules](coding-rules.md) lists them (REQ-T01-06). The
configuration the engine reads is described in [Configuration](configuration.md).

<p align="center"><sub>Part of <a href="https://github.com/gpbcom/harness-scaffold/blob/develop/docs/README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
