<p align="center">
  <h1 align="center">🔌 <code>extension/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>What can be plugged in</b> to <code>hscaffold</code>: the <b>language packs</b>, the <b>adapters</b> to Git hosts,
  project-management tools and AI coding tools, the <b>catalogue</b> of the providers, and the <b>registry</b> that finds
  them all.
</p>

> [!NOTE]
> **Status:** two language packs, four Git host adapters, eight project-management adapters and five AI tool adapters
> exist. A project chooses its own in `harness.yaml`.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`extension/` holds every part a project chooses, and the interfaces these parts implement. The
[engine](../engine/README.md) and the [features](../module/README.md) know the interfaces only, so a pack or an adapter
is added without a change to them. It sits in the `hscaffold` package of the [repository layout](../../../docs/specs/03-technical/repository-layout.md).

| Folder | Holds | Specification |
| --- | --- | --- |
| [`adapter/`](adapter/README.md) | The [Git hosts](adapter/git/README.md), the [project-management tools](adapter/pm/README.md) and the [AI coding tools](adapter/ai/README.md) | [T3](../../../docs/specs/03-technical/t03-git-host-adapters/README.md), [T4](../../../docs/specs/03-technical/t04-project-management-adapters/README.md), [T5](../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md) |
| [`catalog/`](catalog/README.md) | The models of each provider, their tiers and their reasoning levels | [D43](../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) |
| [`pack/`](pack/README.md) | The language packs: Python and TypeScript | [T2](../../../docs/specs/03-technical/t02-language-packs/README.md) |
| [`registry/`](registry/README.md) | Finding packs and adapters, the engine's and those of third parties | [REQ-T01-05](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md) |

## 💼 Business logic

- **The engine's own parts have no privilege.** They are found through the same entry points as a third party's, so the
  interface is proven on them
  ([REQ-T01-05](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
- **A part never uses another one.** A pack or an adapter imports the interfaces, never another pack or adapter, so each
  one can be changed or removed alone.
- **What a tool cannot do is said.** An adapter names each operation its tool lacks, and the features adapt to it.

## ⚙️ How it works

```mermaid
flowchart TD
    CONF["harness.yaml: the tools a project chose"] --> LOOK["adapter/lookup/: find the adapter"]
    LOOK --> REG["registry/: read the entry points"]
    REG --> PACK["pack/: python, typescript"]
    REG --> GIT["adapter/git/"]
    REG --> PM["adapter/pm/"]
    REG --> AI["adapter/ai/"]
    AI --> CAT["catalog/: models, tiers and levels"]
    THIRD["A package of a third party"] --> REG
```

1. **A project names its tools.** `harness.yaml` holds the Git host, the project-management tool, the AI tools and the
   language packs.
2. **Each name is looked up.** [`AdapterLookup`](adapter/lookup/lookup.py) finds the Git host adapter, the
   project-management one and the AI ones, and names no tool in its code.
3. **The registry loads it.** [`registry/`](registry/README.md) reads the entry points of the installed packages, checks
   the class against its interface, and returns it.
4. **The engine calls the interface.** [`host.py`](adapter/git/host.py), [`tool.py`](adapter/pm/tool.py) and
   [`tool.py`](adapter/ai/tool.py) are the interfaces of the three kinds of adapter.
5. **The adapter calls its service.** Every client of a Git host or of a project-management tool subclasses the one
   [`HttpClient`](adapter/http/client.py). It reads the token from the credential store at the first call, sends the
   request, waits and sends it again when the service limits the rate, and turns each failure into an error of the
   adapter's family. [`GitHostClient`](adapter/http/git.py) and [`ProjectToolClient`](adapter/http/pm.py) name the errors
   of each family, and a client holds only what its own service does differently.

## 🕸️ Code graph

![graphify graph of extension](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. The [graph report](.graphify/GRAPH_REPORT.md) lists its
communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension
```

## 📁 Structure

```text
src/hscaffold/extension/
├── .graphify/              # The code graph of this folder, drawn by readmes.py
├── README.md               # This page
├── __init__.py             # Makes the package importable
├── adapter/
│   ├── ai/                 # claude, codex, gemini, cursor and antigravity, and their interface
│   ├── git/                # github, gitlab, bitbucket and plain, and their interface
│   ├── http/               # HttpClient: the one HTTP client under every Git host and project-management client
│   ├── lookup/             # AdapterLookup: from harness.yaml to the adapter
│   └── pm/                 # github, gitlab, jira, linear, notion, shortcut, trello and none, and their interface
├── catalog/                # ProviderCatalogFile, and one YAML file per provider in data/
├── pack/                   # python and typescript, and the interface of a pack
└── registry/               # The registry of the entry points, and the packs installed from a Git repository
```

## ✅ Testing

The tests are in `tests/extension/`, with the same folders, and `tests/contract/` runs the same suite on every pack and
adapter.

```bash
uv run pytest tests/extension -n 2
```

## 📖 Related documentation

- [D54, the engine's code in layers](../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md) and [D3, language packs](../../../docs/specs/06-decisions/product/d3-language-packs.md).
- [I-T01-03, the registry of packs and adapters](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).
- [The repository layout](../../../docs/specs/03-technical/repository-layout.md).

<p align="center"><sub>Part of <a href="../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
