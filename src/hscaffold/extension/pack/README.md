<p align="center">
  <h1 align="center">🧩 <code>pack/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-blue">
</p>

<p align="center">
  The <b>language packs</b> of Harness-Scaffold: one folder per language, each a <b>pack</b> that gives the engine
  everything the harness knows of that language, its <b>skeleton</b>, its <b>commands</b>, its <b>hooks</b>, its
  <b>rules</b> and its <b>convention tests</b>. A language is added by a pack, never by a change to the engine.
</p>

> [!NOTE]
> **Status:** the `LanguagePack` interface is written, and the first-party packs `python` and `typescript`, and the
> generic pack `generic`, are registered and declare their hook sets as data. Each pack also declares the tree languages its files can be queried in,
> through the optional operation `tree_languages()`, which the structural rules read. The hooks run from that data: the hook runtime reads each shipped
> pack's `pack.<pack>.hook-set` section of `app.yaml` through `HookSetFile`, and calls no operation of the pack. The operations `hook_commands` and
> `checks` are implemented by both packs (the Python ones return an empty list, the TypeScript ones return commands),
> but nothing in `src/` calls them yet: only the tests do, and the registry checks that the attribute exists. The
> other operations of the packs come with later phases of the [roadmap](../../../../docs/specs/00-vision/roadmap/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🧩 The interface and the rule catalogue](#-the-interface-and-the-rule-catalogue)
- [🪝 Declaring hooks](#-declaring-hooks)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder holds the first-party language packs, one sub-folder each: [`python/`](python/), [`typescript/`](typescript/) and
[`generic/`](generic/).
It also holds [`pack.py`](pack.py), the abstract `LanguagePack` class that every pack implements. The folder is not a
container of code of its own: its code is the interface, and the packs are the sub-folders. It sits in the `pack/` layer
of [the repository layout](../../../../docs/specs/03-technical/repository-layout.md). A pack imports the engine's interfaces
and never another pack or adapter.

| Delivers | Specification |
| --- | --- |
| The language pack interface every pack implements | [I-T02-01](../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) |
| The languages whose syntax trees a `structure` rule queries, declared by each pack | [I-T02-01](../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [BR-F7-07](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), [D45](../../../../docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md) |
| A language is added by a pack, never by changing the engine | [REQ-T02-01](../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md) |
| The generic pack, which runs the commands a project declares in any language | [REQ-T02-06](../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md) |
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
    engine["Engine: hscaffold hook format and check"] --> sets["HookSetFile.installed"]
    sets --> registry["Registry of language packs"]
    registry --> python["python/ PythonPack"]
    registry --> typescript["typescript/ TypeScriptPack"]
    registry --> generic["generic/ GenericPack"]
    python --> pyset["pack.python.hook-set of app.yaml"]
    typescript --> tsset["pack.typescript.hook-set of app.yaml"]
    generic --> gset["languages entry generic of harness.yaml"]
    pyset --> run["Formatter on the edited file, then the checks of the touched layers"]
    tsset --> run
```

1. **The engine finds the packs by their entry points.** Each pack is registered in the group `hscaffold.language_packs`
   of [`pyproject.toml`](../../../../pyproject.toml), so the engine loads it without importing it by name.
2. **A pack declares its hooks as data.** Its hook set lists one `formatters` entry and any number of `checks`
   entries. A shipped pack's hook set is its `pack.<pack>.hook-set` section of [`app.yaml`](../../conf/app.yaml), and
   the engine reads it with no change of its own (REQ-T02-01).
3. **The formatter runs on the edited file.** The `format-edited` hook, which the Claude adapter wires to the tool's
   `PostToolUse` event, goes through the hook sets of every installed pack in order, and takes the first formatter
   whose pattern is found (`re.search`) in the edited path. It does nothing for a file that no longer exists, or when
   `rules.hooks.format` is off. It checks the formatter's `needs` against the working folder of the event, and runs the
   command, with `{file}` replaced by that path, as an argument list in that folder, for at most 120 seconds. A
   formatter that fails or times out leaves the file as it was.
4. **The checks run on the worker's changes.** The `check-touched` hook, wired to the `SubagentStop` event, acts only in
   a linked Git worktree. It lists the files the worker changed (`git status --porcelain`, untracked files included,
   deleted ones left out), and for every check of every pack's hook set, it matches the check's pattern against that
   list. It then runs each matching check once, with `{files}` replaced by the matched paths, in the top of the
   worktree, for at most 300 seconds. A heavy check is not run: it is left to the verifier (UC-F7-04, [Declaring
   hooks](#-declaring-hooks)). While `rules.hooks.max-fix-rounds` (default 2) is not used up, failures go back to the
   worker, and after that the hook lets it go with a note that the verifier will report them.
5. **Nothing is blocked by a missing tool.** A missing `needs` file or tool becomes a message, and the hook allows the
   work. The formatter hook always allows. The check hook alone can send the worker back, for a check that ran and
   failed (BR-F7-03).

## 🧩 The interface and the rule catalogue

### `LanguagePack`

[`LanguagePack`](pack.py) is the abstract base of every pack, the interface of
[I-T02-01](../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). Its
constructor takes an optional logger. A pack holds no state beyond its helpers, calls no network, never prints and never
exits: it only says what to run, write and check, and the engine acts on the answer. Its class attributes are
`INTERFACE_VERSION` (`"1"`), `COMMAND_NAMES` (`install`, `format`, `lint`, `typecheck`, `test`), `OPERATIONS` (the
twelve names below) and `CONTRACT`, the [`RegistryContract`](../../model/extension/registry/contract/contract.py) of kind
`language-pack` that the registry checks a pack against.

| Operation | Takes | Returns | Raises |
| --- | --- | --- | --- |
| `describe()` | Nothing | `PackDescription`: id, name, extensions, interface version, toolchains and comment styles, one `ExtensionCommentStyle` per extension | |
| `recognise(folder)` | The folder to look in | `PackRecognition` (folders and package manager), or `None` when the language is not found | |
| `skeleton(config, folders)` | The `HarnessConfig` and the folders the pack may write in | The `SkeletonFile` list to write, none written here | `SELanguagePackTargetOutsideError` when a target is outside the folders |
| `commands(toolchain)` | One of the toolchains of `describe` | The `ToolchainCommand` list: at least the five `COMMAND_NAMES`, plus `e2e` where there is one | `SELanguagePackToolchainUnknownError` |
| `checks(changed_paths)` | The paths that changed | The commands that check them | |
| `hook_commands(path)` | One file | The command that formats it and the one that checks it, empty for a file the pack does not own | |
| `ci_steps(config)` | The `HarnessConfig` | The `CiStep` list | |
| `config_files()` | Nothing | The name patterns of the tools' configuration files | |
| `read_settings(file)` | One configuration file | The `PackSetting` list found | `SELanguagePackSettingsUnreadableError`, naming the file and the line |
| `rules()` | Nothing | The `PackRule` list the pack enforces | |
| `agent_instructions(kind)` | The kind of instruction | The instruction lines, empty for an unknown kind | |
| `scan(path, source)` | A path and its text | The `CodeItem` list, with one of kind `gap` for a file the pack cannot parse | |
| `tree_languages()` | Nothing | The `TreeLanguage` list of the languages whose syntax trees a `structure` rule can query, empty by default | |

Every operation is abstract, so a pack that leaves one out cannot be built. The Python pack answers some with an empty
list until the phase that fills them (see its [status](python/README.md)).

Three optional operations and one flag sit beside them. None is abstract, and none is in `OPERATIONS`. Their defaults are those of the base class:

- `TAKES_COMMANDS` is a class flag, `False` by default. A pack that takes no commands refuses an entry of `languages` that
  holds `commands`: `configured(config)` raises `SELanguagePackCommandsRefusedError`, whose exit code is usage. The
  generic pack sets it to `True`.
- `configured(config)` returns the pack as its `languages` entry sets it. The base class returns the pack itself.
- `lacks()` lists the commands the pack lacks, each as a `PackLack` with its replacement. The base class returns none.
- `propose_commands(folder)` lists the commands an existing project holds, as `CommandProposal`s, each with its file
  and line. The base class returns none. The generic pack writes nothing when it proposes them: `adopt` decides.

`tree_languages()` is the one operation that is not abstract and not in `OPERATIONS`: it is the Proposed operation of
I-T02-01, so a pack written before it still passes the registry's check, and the base class answers an empty list. The
engine names no language itself. [`PackTreeLanguages`](../../module/rule/structure/language/language.py) asks every
installed pack for its list, and a `structure` rule takes the language of a file from the first list entry whose suffixes
hold the file's suffix.

| Pack | Language | Suffixes | Grammar module | Function that returns it |
| --- | --- | --- | --- | --- |
| [`python`](python/README.md) | `python` | `.py`, `.pyi` | `tree_sitter_python` | `language` |
| [`typescript`](typescript/README.md) | `typescript` | `.ts`, `.mts`, `.cts` | `tree_sitter_typescript` | `language_typescript` |
| [`typescript`](typescript/README.md) | `tsx` | `.tsx` | `tree_sitter_typescript` | `language_tsx` |

The `TreeLanguage` model of each entry is in [`model/extension/pack/tree/`](../../model/extension/pack/tree/). The grammar
of a language is loaded by the tree-sitter engine, from the module and function the pack names.

`code_models(path, source)` is another optional operation, not abstract and not in `OPERATIONS`. It lists the data models
and the migrations of one source file as `CodeModel`s, so that the data model pages can be checked against the code
([BR-F4-12](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md)).
A language is added by a pack that answers it, never by a change to the engine
([REQ-T02-01](../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)).
The base class returns an empty list, so a pack written before it still passes the registry's check. The Python pack
answers it with [`PythonModelReader`](python/README.md) and [`PythonMigrationReader`](python/README.md).
The `CodeModel` model is in [`model/extension/pack/code/model/`](../../model/extension/pack/code/model/).

### `PackRuleCatalog`

[`PackRuleCatalog`](catalog.py) is the one helper both packs share. It takes the folder of a pack.

| Method | What it does |
| --- | --- |
| `rules()` | Reads the `pack.<pack>.rules` section of `app.yaml` for a shipped pack, or `rule/rules.yaml` beside the module of one that is not shipped, and returns one `PackRule` per entry of its `rules` list, in file order. An entry is validated as a model: a bad name, statement or list of enforcers raises `SEPackRuleInvalidName`, `SEPackRuleInvalidStatement` or `SEPackRuleInvalidEnforcers`. A file that is not a mapping gives no rule |
| `files(prefix)` | Lists, without writing, one `SkeletonFile` per template below `convention/` of the pack's templates (`conf/templates/pack/<pack>/`, or `templates/` beside the module of a pack that is not shipped), sorted by template path. Each target is `<prefix>tests/convention/<path>`, with the `.tpl` dropped and the dashes of a `.py` or `.py.txt` name written as underscores. The prefix is `""` for the project root or a folder followed by a slash |

A pack with no convention templates has no convention suite: its rules name commands as enforcers, as the
[TypeScript pack](typescript/README.md) does. The catalogue file is the same shape for every language: `rules:` then, per
entry, a `name`, a `statement` and its `enforcers`.

## 🪝 Declaring hooks

A hook is one entry of the pack's hook set. Each entry has these parts:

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
packs, whose facades `PythonPack` and `TypeScriptPack` are the most connected nodes.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/pack
```

**Where a pack's data sits.** A shipped pack keeps its data in `src/hscaffold/conf/`: its hook set, its interview fragment and
its rules are the `pack.<pack>.hook-set`, `pack.<pack>.interview` and `pack.<pack>.rules` sections of `app.yaml`, and its
templates are in `conf/templates/pack/<pack>/`. A pack that is not shipped keeps its catalogue and its templates in its own
folder, beside its module, as [`catalog.py`](catalog.py) reads them.

## 📁 Structure

```text
pack/
├── .graphify/             # The code graph and its report
├── README.md              # This page
├── __init__.py            # Empty: the package of the packs
├── catalog.py             # PackRuleCatalog: reads a pack's rules, lists its convention suite
├── pack.py                # LanguagePack: the interface every pack implements
├── python/                # The Python pack
│   ├── .graphify/         # Its code graph and report
│   ├── README.md
│   ├── __init__.py
│   └── python.py          # PythonPack
└── typescript/            # The TypeScript pack
    ├── .graphify/         # Its code graph and report
    ├── README.md
    ├── __init__.py
    └── typescript.py      # TypeScriptPack
├── generic/               # The generic pack, for a project in any language
│   ├── .graphify/         # Its code graph and report
│   ├── README.md
│   ├── __init__.py
│   ├── generic.py         # GenericPack
│   └── proposal/          # The proposals for adopt: CommandProposer and its three sources

../conf/                   # Shipped with the engine, beside the extension
├── app.yaml               # pack.python and pack.typescript: the hook sets, the interview fragments and the rules
└── templates/pack/        # The files of a generated project
    ├── python/            # The Python templates and the convention suite
    └── typescript/        # The TypeScript templates, per test runner
```

## 📖 Related documentation

- [t02-language-packs](../../../../docs/specs/03-technical/t02-language-packs/README.md): the specification of the packs.
- [I-T02-01, the language pack interface](../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).
- [UC-F7-04, format and check edited files through hooks](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md)
  and [BR-F7-03, a hook never fails on a missing tool](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md).
- [REQ-T13-01, one catalogue of hooks, run through hscaffold](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md).
- [The Python pack](python/README.md), [the TypeScript pack](typescript/README.md) and [the generic pack](generic/README.md).
- [The repository layout](../../../../docs/specs/03-technical/repository-layout.md): where the packs sit.

<p align="center">
  <sub>Harness-Scaffold, language packs · Apache-2.0</sub>
</p>
