<p align="center">
  <h1 align="center">🧩 <code>extension/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Entry points" src="https://img.shields.io/badge/plug--ins-entry%20points-009688">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>What can be plugged in</b> to <code>hscaffold</code>: the <b>language packs</b>, the <b>adapters</b> to Git hosts,
  project-management tools and AI coding tools, the <b>catalogue</b> of the AI providers, and the <b>registry</b> that finds
  them all. The engine's own parts are found <b>the same way as a third party's</b>.
</p>

> [!NOTE]
> **Status:** built. Two language packs (Python, TypeScript), four Git host adapters, seven project-management adapters,
> five AI tool adapters and one screen capture driver (`playwright`) are registered. A project chooses its own in `harness.yaml`. The GitLab project-management
> adapter is the one still to come, in [`adapter/pm/gitlab/`](adapter/pm/gitlab/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`extension/` is the middle layer of the code of `hscaffold`. It uses only [`core/`](../core/README.md) and
[`model/`](../model/README.md), and is used by [`engine/`](../engine/README.md), [`module/`](../module/README.md) and
[`command/`](../command/README.md) ([D54](../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)).
Nothing in it imports the engine, a module or the command line, so a pack or an adapter can be tested and replaced alone.

| Folder | Holds | Interface it defines | Specification |
| --- | --- | --- | --- |
| [`registry/`](registry/README.md) | `Registry`, which reads the entry points of the installed packages and checks each class against the contract of its kind, and `PackSource`, which installs data packs from a Git repository | [I-T01-03](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) | [REQ-T01-05](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [REQ-T01-07](../../../docs/specs/03-technical/t01-engine-core/README.md) |
| [`pack/`](pack/README.md) | `LanguagePack`, the Python, TypeScript and generic packs, and `PackRuleCatalog` that reads a pack's rules | [I-T02-01](../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) | [T2](../../../docs/specs/03-technical/t02-language-packs/README.md) |
| [`adapter/`](adapter/README.md) | The Git host, project-management and AI tool adapters, the screen capture interface and its driver, their shared HTTP client, and `AdapterLookup` | [I-T03-01](../../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [I-T04-01](../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), [T5](../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md) | [T3](../../../docs/specs/03-technical/t03-git-host-adapters/README.md), [T4](../../../docs/specs/03-technical/t04-project-management-adapters/README.md), [T5](../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md) |
| [`catalog/`](catalog/README.md) | `ProviderCatalogFile`, which reads the models, tiers and reasoning levels of one AI provider from its YAML file | none | [D43](../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) |

### The five kinds the registry knows

| Kind (`RegistryKind`) | Entry-point group | Registered names | Interface |
| --- | --- | --- | --- |
| Language pack | `hscaffold.language_packs` | `python`, `typescript`, `generic` | `LanguagePack` in [`pack/pack.py`](pack/pack.py) |
| Git host | `hscaffold.git_hosts` | `github`, `bitbucket`, `gitlab`, `plain` | `GitHostAdapter` in [`adapter/git/host.py`](adapter/git/host.py) |
| Project-management tool | `hscaffold.pm_tools` | `none`, `jira`, `linear`, `shortcut`, `notion`, `github-projects`, `trello` | `ProjectToolAdapter` in [`adapter/pm/tool.py`](adapter/pm/tool.py) |
| AI tool | `hscaffold.ai_tools` | `claude-code`, `codex`, `gemini`, `cursor`, `antigravity` | `AiToolAdapter` in [`adapter/ai/tool.py`](adapter/ai/tool.py) |
| Screen capture | `hscaffold.captures` | `playwright` | `Capture` in [`adapter/capture/capture.py`](adapter/capture/capture.py) |

The names are declared in [`pyproject.toml`](../../../pyproject.toml), and a third-party package declares its own in the same
groups. Its code imports `hscaffold.extension.pack` and `hscaffold.extension.adapter`.

**Shipped data sits outside this folder.** The first-party packs and adapters keep their data in
[`conf/`](../conf), not in `extension/`: the hook sets, the interview fragments and the rules of the packs are the
`pack.<pack>.*` sections of [`app.yaml`](../conf/app.yaml), their templates are in `conf/templates/pack/`, and the issue
forms of the Git hosts are in `conf/templates/adapter/git/`. A third-party pack or adapter keeps its own files beside its
module, in its own package, and the engine reads them the same way ([`pack/README.md`](pack/README.md) says which).

### The two interfaces this README describes

The folders have READMEs of their own. Two members are summarised here because they are what the layers above call.

**`LanguagePack`** ([`pack/pack.py`](pack/pack.py)) has 12 operations, each abstract:

| Operation | Gives | Python | TypeScript |
| --- | --- | --- | --- |
| `describe()` | The id, name, file extensions, toolchains and comment styles | `python`, `.py`, toolchains `default` (uv, ruff, mypy, pytest) and `poetry` | `typescript` and its toolchains `default` (pnpm), `npm` and `jest` |
| `recognise(folder)` | The folders the language owns in an existing project | Always `None` | Folders and the package manager, from the lock file or the manifest field |
| `skeleton(config, folders)` | The files of a new project, written by nobody | From its templates | A Vite application and its checks |
| `commands(toolchain)`, `checks(paths)`, `hook_commands(path)` | The toolchain's commands, the commands that check some paths, and those a hook runs for one file | Yes | Yes |
| `ci_steps(config)` | The steps of the continuous integration | Yes | Yes |
| `config_files()`, `read_settings(file)` | The name patterns of the tools' configuration files, and the settings in one | Always empty | The ESLint, Prettier and `tsconfig` readers |
| `rules()`, `agent_instructions(kind)` | The rules the pack enforces, and the instructions it gives an agent | Rules from its catalogue, instructions always empty | Rules from its catalogue, instructions from its `INSTRUCTIONS` table |
| `scan(path, source)` | The classes, functions and routes of a source file | Always empty | `TypeScriptCodeItemScanner` |

What `src/` calls today: `describe`, `commands`, `skeleton` and `rules`, from `module/setup` and `module/rule`. Nothing in
`src/` calls `recognise`, `read_settings`, `scan`, `checks`, `hook_commands`, `ci_steps`, `config_files` or
`agent_instructions` yet: the adoption tickets of [`module/adoption/`](../module/adoption/README.md) (P7) and the hooks of
later tickets are their callers.

**`ProviderCatalogFile`** ([`catalog/provider/provider.py`](catalog/provider/provider.py)) reads the
`model-catalog.<provider>` entry of [`conf/app.yaml`](../conf/app.yaml) into a `ProviderCatalog`: `path(provider)`, `providers()` (the
providers that have an entry) and `read(provider)`. Four entries ship: `anthropic` (tiers strong, mid and light on `opus`,
`sonnet` and `haiku`, reasoning kind `effort`), `google` (`gemini-2.5-pro`, `-flash`, `-flash-lite`, `thinking-budget`),
`openai` (`gpt-5-codex`, `gpt-5`, `gpt-5-codex-mini`, `reasoning-effort`) and `cursor` (the single model `default` on every
tier). The Anthropic entry holds the value `not-known` for the turn limit, the context size and the prices of its models. An
unreadable, missing, unparsable or invalid entry raises `SECatalogMissing`, `SECatalogUnreadable`, `SECatalogUnparsable` or `SECatalogInvalid`.

## 💼 Business logic

- **The engine's own parts have no privilege.** They are found through the same entry points as a third party's, so the
  interface is proven on them
  ([REQ-T01-05](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
- **A part never uses another part.** A pack or an adapter imports the interfaces, never another pack or adapter, so each
  one can be changed or removed alone. A test of `tests/convention/` holds the rule.
- **A class that breaks its contract is refused when it is loaded.** The registry checks that the class declares an
  interface version the engine speaks, and that every operation of its kind is a callable attribute.
- **What a tool cannot do is said.** An adapter names each operation its tool lacks, as a degradation or a lack, and the
  features adapt to it.
- **Models and tiers are data.** The models of each provider are in YAML, so a new model needs no code
  ([D43](../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)).
- **A pack installed from Git is versioned, signed and pinned.** `PackSource` previews, verifies and then installs, and
  a workflow pack may not name a provider, a tool or a model
  ([REQ-T01-07](../../../docs/specs/03-technical/t01-engine-core/README.md)).

## ⚙️ How it works

```mermaid
flowchart TD
    CONF["HarnessConfig, read from harness.yaml"] --> LOOK["adapter/lookup: AdapterLookup"]
    LOOK --> REG["registry/: Registry"]
    EP["Entry points of every installed package, first-party and third-party"] --> REG
    REG --> PACK["pack/: python, typescript, generic"]
    REG --> GIT["adapter/git/"]
    REG --> PM["adapter/pm/"]
    REG --> AI["adapter/ai/"]
    AI --> CAT["catalog/: tiers and models"]
    GIT --> HTTP["adapter/http/: HttpClient"]
    PM --> HTTP
    REG --> SRC["registry/source: PackSource, from a Git repository"]
```

1. **A project names its parts.** `harness.yaml` holds `git.host`, `project-management.tool`, the `ai-tools` and the
   languages.
2. **The registry reads the entry points.** `Registry.scan(kind)` goes through the installed distributions, keeps the
   entry points of the kind's group, and builds one `RegistryEntry` per name. Two packages that declare one name for one
   kind raise `SERegistryDuplicateNameError`. `names(kind)` imports nothing.
3. **A name is loaded and checked.** `get(kind, name)` imports the class, then `verify` checks the version it declares
   against the contract and the callable operations. A missing name raises `SERegistryUnknownNameError`, an import failure
   `SERegistryImportError` and a broken contract `SERegistryContractError`. A kind given no contract is checked for the
   version `"1"` only.
4. **The lookup builds it.** `AdapterLookup` of [`adapter/lookup/`](adapter/README.md) gives the layers above the adapter
   the configuration chose.
5. **The layers above call the interface.** They know `GitHostAdapter`, `ProjectToolAdapter`, `AiToolAdapter` and
   `LanguagePack`, never a tool.
6. **A tool is reached.** Over HTTPS through the one [`HttpClient`](adapter/http/client.py), with Git, or through the tool's own
   process.

## 🕸️ Code graph

![graphify graph of extension](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder and its sub-folders,
its tests left out: each node is a module, a class, a function or a method, each colour a community of code that works
together, and a dashed edge a link graphify inferred rather than read. The graphs of the four folders are in their own
READMEs.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension
```

## 📁 Structure

```text
src/hscaffold/extension/
├── .graphify/       # The code graph of this folder, drawn by readmes.py
├── README.md        # This page
├── __init__.py      # Makes the package importable
├── adapter/
│   ├── ai/          # AiToolAdapter, and the adapters of claude-code, codex, gemini, cursor and antigravity
│   ├── capture/     # Capture, the screen capture interface, and its playwright driver
│   ├── git/         # GitHostAdapter, and the adapters of github, gitlab, bitbucket and plain Git
│   ├── http/        # HttpClient: the one HTTP client under every Git host and project-management client
│   ├── lookup/      # AdapterLookup: from harness.yaml to the adapters
│   └── pm/          # ProjectToolAdapter, and the adapters of seven tools, GitLab still to come
├── catalog/         # ProviderCatalogFile, which reads the model-catalog section of app.yaml
├── pack/            # LanguagePack, PackRuleCatalog, and the packs python, typescript and generic
└── registry/        # Registry of the entry points, and PackSource for the packs installed from a Git repository
```

## ✅ Testing

The tests are in [`tests/extension/`](../../../tests/extension), with the same folders, and
[`tests/contract/`](../../../tests/contract/README.md) runs the same suite on every pack and adapter.

```bash
uv run pytest tests/extension tests/contract -n 2
```

## 📖 Related documentation

- [D54, the engine's code in layers](../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)
  and [D3, language packs](../../../docs/specs/06-decisions/product/d3-language-packs.md).
- [I-T01-03, the registry of packs and adapters](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).
- [The repository layout](../../../docs/specs/03-technical/repository-layout.md).

<p align="center"><sub>Part of <a href="../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
