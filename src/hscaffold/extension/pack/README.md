<p align="center">
  <h1 align="center">🧩 <code>pack/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-blue">
</p>

<p align="center">
  The <b>language packs</b> of Harness-Scaffold: one folder per language, each a <b>pack</b> that gives the engine
  everything the harness knows of that language, its <b>skeleton</b>, its <b>commands</b>, its <b>hooks</b>, its
  <b>rules</b> and its <b>convention tests</b>. A language is added by a pack, never by a change to the engine.
</p>

> [!NOTE]
> **Status:** the `LanguagePack` interface is written, and the first-party packs `python` and `typescript` are
> registered and declare their hook sets as data. The engine's operations that read those hook sets (`hook_commands`
> and `checks`) are filled from P2 of the [roadmap](../../../../docs/specs/00-vision/roadmap/README.md) on, with the other
> operations of the packs.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🪝 Declaring hooks](#-declaring-hooks)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder holds the first-party language packs, one sub-folder each: [`python/`](python/) and [`typescript/`](typescript/).
It also holds [`pack.py`](pack.py), the abstract `LanguagePack` class that every pack implements. The folder is not a
container of code of its own: its code is the interface, and the packs are the sub-folders. It sits in the `pack/` layer
of [the repository layout](../../../../docs/specs/03-technical/repository-layout.md). A pack imports the engine's interfaces
and never another pack or adapter.

| Delivers | Specification |
| --- | --- |
| The language pack interface every pack implements | [I-T02-01](../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) |
| A language is added by a pack, never by changing the engine | [REQ-T02-01](../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md) |
| The Python pack, with uv, ruff, mypy and pytest | [REQ-T02-02](../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md) |
| The formatter and layer checks of a language, as pack data | [UC-F7-04](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md) |
| The hooks are one catalogue, run through `hscaffold hook` | [REQ-T13-01](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) |
| Language packs as a means of supporting several languages | [D3](../../../../docs/specs/06-decisions/product/d3-language-packs.md) |

## 💼 Business logic

- **A new language costs one folder.** A team that needs Go or Rust adds a pack, and the engine, its wizard and its
  hooks pick it up through the registry, so that no tested engine code changes for a language (REQ-T02-01).
- **A pack says everything about its language.** Its formatter, its checks, its rules and its commands are written in the
  pack, so that a reader finds a language's behaviour in one place (I-T02-01). Its description also declares how a
  comment is written in each of its file types, which is how the engine reads and writes the header of an override
  without knowing the language.
- **A hook never fails a task for a missing tool.** A pack's formatter or check names the files it needs. When one is
  missing the hook reports it and exits successfully, and the done check decides (BR-F7-03).
- **Light checks are fast enough for every worker, heavy ones are not.** Each check states its cost class. A light check
  runs when a worker stops; a heavy one, such as a type check of the whole project, is left to the verifier, so that a
  worker is never held up by a slow run (UC-F7-04).

## ⚙️ How it works

```mermaid
flowchart LR
    engine["Engine: hscaffold hook format and check"] --> registry["Registry of language packs"]
    registry --> python["python/ PythonPack"]
    registry --> typescript["typescript/ TypeScriptPack"]
    python --> pyset["hook/hook-set.yaml"]
    typescript --> tsset["hook/hook-set.yaml"]
    pyset --> run["Formatter on the edited file, then the checks of the touched layers"]
    tsset --> run
```

1. **The engine finds the packs by their entry points.** Each pack is registered in the group `hscaffold.language_packs`
   of [`pyproject.toml`](../../../../pyproject.toml), so the engine loads it without importing it by name.
2. **A pack declares its hooks as data.** Its `hook/hook-set.yaml` lists one `formatters` entry and any number of
   `checks` entries. The file sits beside the pack's module, and the engine reads it with no change of its own
   (REQ-T02-01).
3. **The formatter runs on the edited file.** The `format-edited` hook of the AI coding tool finds the formatter whose
   pattern matches the path, checks its `needs`, and runs its command with `{file}` replaced by that one file.
4. **The checks run on the worker's changes.** The `check-touched` hook of a worker groups the changed files by layer,
   and runs the light checks of each layer in the worker's worktree. Heavy checks are left to the verifier's done check
   (UC-F7-04, [Declaring hooks](#-declaring-hooks)).
5. **Nothing is blocked by a missing tool.** A missing file or tool is printed, the hook exits 0, and the task finishes
   (BR-F7-03).

## 🪝 Declaring hooks

A hook is one entry of the pack's `hook/hook-set.yaml`. Each entry has these parts:

| Part | Holds |
| --- | --- |
| `name` | The name shown when the hook runs, for example `ruff check` |
| `pattern` | A regular expression on the path of the file, for example `\.py$` |
| `command` | The command as a list of arguments, with `{file}` in a formatter, or `{files}` in a check, replaced by the matched paths |
| `needs` | The relative POSIX paths that must exist before the command runs, for example `pyproject.toml` |
| `cost-class` | `light` or `heavy`. A formatter has none. Light checks run when a worker stops, heavy checks are left to the verifier |

For example, the start of the Python pack's file declares:

```yaml
pack: python
formatters:
  - name: ruff format
    pattern: '\.py$'
    command: [uv, run, ruff, format, "{file}"]
    needs: [pyproject.toml]
checks:
  - name: ruff check
    pattern: '\.py$'
    command: [uv, run, ruff, check, "{files}"]
    needs: [pyproject.toml]
    cost-class: light
```

The model of a hook is checked when the file is read: a formatter's command needs an item with `{file}`, a check's
`cost-class` must be a known one, and each `needs` entry is validated. A pack that adds a hook writes one entry here and
nothing in the engine, so the same hook runs on every AI coding tool through `hscaffold hook <name>` (REQ-T13-01).

## 🕸️ Code graph

![graphify graph of pack](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. The graph holds the `LanguagePack` interface and the code of both
packs, whose facades `PythonPack` and `TypeScriptPack` are the most connected nodes. The [graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/pack
```

## 📁 Structure

```text
pack/
├── .graphify/             # The code graph and its report
├── README.md              # This page
├── __init__.py            # Empty: the package of the packs
├── catalog.py             # PackRuleCatalog: reads a pack's rules, lists its convention suite
├── pack.py                # LanguagePack: the interface every pack implements
├── python/                # The Python pack
│   ├── README.md
│   └── hook/
│       └── hook-set.yaml  # The Python formatter and checks
└── typescript/            # The TypeScript pack
    ├── README.md
    └── hook/
        └── hook-set.yaml  # The Prettier formatter and the TypeScript checks
```

## 📖 Related documentation

- [t02-language-packs](../../../../docs/specs/03-technical/t02-language-packs/README.md): the specification of the packs.
- [I-T02-01, the language pack interface](../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).
- [UC-F7-04, format and check edited files through hooks](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md)
  and [BR-F7-03, a hook never fails on a missing tool](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md).
- [REQ-T13-01, one catalogue of hooks, run through hscaffold](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md).
- [The Python pack](python/README.md) and [the TypeScript pack](typescript/README.md).
- [The repository layout](../../../../docs/specs/03-technical/repository-layout.md): where the packs sit.

<p align="center">
  <sub>Harness-Scaffold, language packs · Apache-2.0</sub>
</p>
