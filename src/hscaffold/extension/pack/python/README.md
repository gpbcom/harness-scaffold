<p align="center">
  <h1 align="center">🐍 <code>python/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="uv" src="https://img.shields.io/badge/toolchain-uv-261230">
  <img alt="Ruff, mypy, pytest" src="https://img.shields.io/badge/checks-ruff%20%C2%B7%20mypy%20%C2%B7%20pytest-0A9EDC">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-blue">
</p>

<p align="center">
  The <b>Python language pack</b> of Harness-Scaffold: it describes how a Python project is set up and checked, with
  <b>uv</b>, <b>ruff</b>, <b>mypy</b> and <b>pytest</b> by default, and <b>Poetry</b> as a variant. It gives the
  engine the <b>skeleton</b> of a project, the <b>commands</b> of its toolchain and the <b>rules</b> of SimpleERP's
  coding conventions, with the <b>convention tests</b> that enforce them.
</p>

> [!NOTE]
> **Status:** the pack declares its two toolchains, lists the skeleton and the commands, lists its rules and writes
> their convention suite, recognises the Python projects of a folder, reads the settings of the ruff, mypy and
> `.editorconfig` files, and is registered as an entry point. Its other operations (checks, hook commands and agent
> instructions) answer nothing yet, and the hooks run from the `pack.python.hook-set` section of `app.yaml`, not
> from those operations: they are filled from P2 of the
> [roadmap](../../../../../docs/specs/00-vision/roadmap/README.md) on, with the language packs of
> [t02-language-packs](../../../../../docs/specs/03-technical/t02-language-packs/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🔎 Recognition](#-recognition)
- [🧹 Linter](#-linter)
- [🧩 The pack class](#-the-pack-class)
- [🔍 The code scanner](#the-code-scanner)
- [🗃️ Data models and migrations](#️-data-models-and-migrations)
- [📏 Rules and convention suite](#-rules-and-convention-suite)
- [🧱 Templates](#-templates)
- [🧭 Interview fragment](#-interview-fragment)
- [🪝 Hooks](#-hooks)
- [📦 Release](#-release)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The Python pack is one of the language packs of the engine. It is the pack that a project chooses when its code is
Python, and it is used by `hscaffold init` once P2 brings it. It lives in `src/hscaffold/extension/pack/python/`, under the
`pack/` layer of [the repository layout](../../../../../docs/specs/03-technical/repository-layout.md), and it imports
only the engine's own models and its base class, `LanguagePack`. No other pack or adapter is imported from here.

| Delivers | Specification |
| --- | --- |
| The Python pack with uv, ruff, mypy and pytest, and the Poetry variant | [REQ-T02-02](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md) |
| Variants of a pack for other tools (Poetry) | [REQ-T02-05](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) |
| Extracting the rules of the ruff, mypy and `.editorconfig` configuration | [UC-F2-03](../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md) |
| Every extracted rule cites its source file and line | [BR-F2-02](../../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md) |
| The language pack interface the pack implements | [I-T02-01](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) |
| Recognising an existing Python project from its marker files | [UC-F2-01](../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md) |
| The convention tests of the pack, run with `uv run pytest tests/convention` | [UC-F7-03](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md) |
| The rules come from the language pack, only when it is chosen | [BR-F7-05](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md) |
| The Python pack ships the rules of SimpleERP's `AGENT.md` and their tests | [D21](../../../../../docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md) |
| The toolchain is chosen per pack in the wizard | [D39](../../../../../docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md) |
| Language packs as a means of supporting several languages | [D3](../../../../../docs/specs/06-decisions/product/d3-language-packs.md) |
| The edited file is formatted, and the worker's change is checked, through hooks | [UC-F7-04](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md) |
| A hook never fails on a missing tool | [BR-F7-03](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md) |
| The hooks are one catalogue, run through `hscaffold hook` | [REQ-T13-01](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) |
| A language is added by a pack, never by changing the engine | [REQ-T02-01](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md) |

## 💼 Business logic

- **A project starts with the tools its team expects.** The default toolchain sets up a Python project with uv, and
  its checks run with ruff, mypy and pytest, so that every project the engine creates is built the same way (REQ-T02-02).
- **A team that uses Poetry keeps Poetry.** The `poetry` toolchain offers the same five commands through Poetry, with
  its own `pyproject.toml`, so that the choice of tool is made once, in the wizard, and not forced (REQ-T02-05, D39).
- **A project's code follows SimpleERP's conventions, checked by tests.** The forty rules of the pack are the coding
  conventions of SimpleERP's `AGENT.md` (D21). Each one has a convention test that fails with the file and the rule
  named, so a break is caught by a test and not by a reviewer (UC-F7-03, [Rules and convention suite](#-rules-and-convention-suite)).
- **Rules come with the language.** A Python rule is written into a project only when Python is chosen, so a
  TypeScript-only project never reads them (BR-F7-05).
- **An undeclared toolchain is refused.** Asking for a toolchain the pack does not declare stops with an error that
  names the toolchains it does declare, so a typing mistake never produces a half-set project (I-T02-01).
- **A project's existing linter rules are read, not retyped.** The pack reads the rules that a Python project's ruff,
  mypy and `.editorconfig` files already set, and each one cites the file and the line it was read from (UC-F2-03,
  BR-F2-02, [Linter](#-linter)). A `pytest.ini` is refused rather than skipped, as no reader for it exists yet.
- **Nothing is written without a plan.** The skeleton is only listed. The engine decides what to write, and the pack
  only says which files a Python project needs (I-T02-01).
- **Edited Python code is formatted at once.** Each edit of a `.py` file is formatted with `ruff format`, so that style
  never reaches the person's review (UC-F7-04).
- **Light checks come back to the worker, heavy ones to the verifier.** Ruff's lint and format checks run when a worker
  stops, and at most twice for each task. Mypy and the test collection are heavy and are left to the verifier's done
  check, so a worker is not held up by a slow run (UC-F7-04, [Hooks](#-hooks)).
- **A missing tool never fails a task.** When `ruff` is missing, or a check's `pyproject.toml`, the hook reports it
  and exits successfully, and the done check decides (BR-F7-03).
- **Python's options join the questions only when Python is chosen.** The pack's interview fragment adds its options
  to the questions of the requirements interview, and a project that does not use Python never sees them (see
  [Interview fragment](#-interview-fragment)).

## ⚙️ How it works

```mermaid
flowchart LR
    engine["Engine: init and the commands"] --> pack["PythonPack (python.py)"]
    pack --> desc["describe: toolchains default, poetry"]
    pack --> skel["skeleton and toolchain_skeleton"]
    pack --> cmds["commands(toolchain): five per toolchain"]
    pack --> recog["recognise(folder): PythonRecogniser"]
    pack --> rules["rules(): PackRuleCatalog"]
    hookset["HookSetFile (module/rule/hook)"] -->|"reads pack.python.hook-set of app.yaml"| hooks["pack.python.hook-set: one formatter, four checks"]
    hookset -.-> pack
    skel --> tpl["conf/templates/pack/python/: pyproject, package __init__, first test"]
    skel --> conv["conf/templates/pack/python/convention/: scanners, fixtures, two tests"]
    rules --> yaml["pack.python.rules of app.yaml: forty rules"]
    tpl --> project["Generated project: pyproject.toml, src/<package>/, tests/test_project.py"]
    conv --> suite["Generated project: tests/convention/"]
    cmds --> toolchain["install, format, lint, typecheck, test"]
    toolchain --> project
    linter["PythonLinter: config_files and read_settings"] --> ruff["RuffSettingReader"]
    linter --> mypy["MypySettingReader"]
    linter --> editorconfig["EditorConfigSettingReader"]
    pack --> linter
    adopt["Adoption: the linter step of adopt"] -->|"config_files, then read_settings"| linter
```

1. **The pack is found by its entry point.** `pyproject.toml` registers `PythonPack` in the group
   `hscaffold.language_packs` under the name `python`, so the engine loads it without importing the pack by name
   ([`python.py`](python.py)).
2. **The pack describes itself.** `describe()` returns its id `python`, its name, the extension `.py`, the interface
   version, its toolchains, `default` first, then `poetry`, and the comment style of its files, `#` for `.py` and
   `.toml`, held as one `ExtensionCommentStyle` per extension ([`python.py`](python.py)).
3. **The skeleton is listed, never written.** `skeleton()` uses the default toolchain. `toolchain_skeleton()` checks
   that each folder is a relative path, derives the package name and lists, per folder, `pyproject.toml`,
   `src/<package>/__init__.py` and `tests/test_project.py`, then the files of the convention suite. The package name comes
   from `package_name()`, which lower-cases the project name, replaces each run of other characters with one underscore,
   and adds a prefix or a suffix when the name starts with a digit or is a Python keyword.
4. **The templates give the content.** Each file names its template in the [`conf/templates/pack/python/`](../../../conf/templates/pack/python) folder:
   [`pyproject-default.toml.tpl`](../../../conf/templates/pack/python/pyproject-default.toml.tpl) or
   [`pyproject-poetry.toml.tpl`](../../../conf/templates/pack/python/pyproject-poetry.toml.tpl) for the `pyproject.toml`,
   [`package-init.py.tpl`](../../../conf/templates/pack/python/package-init.py.tpl) for the package, and
   [`test-project.py.tpl`](../../../conf/templates/pack/python/test-project.py.tpl) for the first test. `template_path()` gives their path
   without reading them. The `[project] name` is the fixed `generated-project`, since neither toolchain builds the
   project and a free project name is no valid distribution name; the package folder keeps the derived name.
5. **The commands are listed per toolchain.** `commands(toolchain)` returns the five commands of the toolchain, in the
   order install, format, lint, typecheck and test. `install`, `typecheck` and `test` are heavy work, the others light,
   and every command runs in the project root. An undeclared toolchain raises `SELanguagePackToolchainUnknownError`,
   which names the declared ones ([`python.py`](python.py)).
6. **The rules are read from their catalogue.** `rules()` hands the call to [`PackRuleCatalog`](../catalog.py), which every
   pack shares. It reads the `pack.python.rules` section of [`app.yaml`](../../../conf/app.yaml) and gives one rule per entry, each enforced by its scanner
   in the generated `tests/convention/scanner/` folder.
7. **The convention suite is written beside the project.** `PackRuleCatalog.files()` lists the templates of the
   [`conf/templates/pack/python/convention/`](../../../conf/templates/pack/python/convention) folder and names each target below `tests/convention/`. Nothing is
   written by the pack: the engine writes the listed files.

The commands of each toolchain:

| Command | `default` (uv) | `poetry` |
| --- | --- | --- |
| install | `uv sync` | `poetry install` |
| format | `uv run ruff format` | `poetry run ruff format` |
| lint | `uv run ruff check` | `poetry run ruff check` |
| typecheck | `uv run mypy` | `poetry run mypy` |
| test | `uv run pytest` | `poetry run pytest` |

8. **The linter reads the settings of the tools.** `config_files()` and `read_settings(file)` are answered by
   [`PythonLinter`](linter/linter.py), described in [Linter](#-linter). The adoption scan calls `config_files()` on the
   folders it recognised, and the linter step of adopt calls `read_settings(file)` on each configuration file it finds
   ([`module/adoption/`](../../../module/adoption/README.md)), so the settings reach the adoption through that step.

The other operations (`checks`, `hook_commands` and `agent_instructions`) answer nothing yet, and the phases that fill
them are named in the status above.

## 🔎 Recognition

The pack recognises the Python projects of a folder, for the adoption of an existing project
([UC-F2-01](../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)),
through the `recognise(folder)` operation of the [language pack interface](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).
[`PythonRecogniser`](recognition/recogniser.py) does the work and writes nothing. It returns a `PackRecognition`, which
lists the project folders and the package manager, or `None` when the folder holds no Python project.

```mermaid
flowchart TD
    start["recognise(folder)"] --> dir{"Is it a folder?"}
    dir -->|no| none["None"]
    dir -->|yes| root{"Marker file in the folder?"}
    root -->|yes| dot["Folders: ."]
    root -->|no| subs["Direct sub-folders with a marker file"]
    subs -->|none| none
    subs -->|some| names["Folders: their names, sorted"]
    dot --> manager["Package manager: lock file, tool table, Pipfile, requirements.txt"]
    names --> manager
    manager --> result["PackRecognition(folders, package_manager)"]
```

1. **The marker files.** A folder is a Python project when one of `pyproject.toml`, `setup.py`, `requirements.txt` or
   `Pipfile` sits directly in it ([`recogniser.py`](recognition/recogniser.py)).
2. **The project folders.** When the folder given is itself a project, the result names it `.`. Otherwise the recogniser
   looks at the direct sub-folders, sorted by name, and keeps those that hold a marker file. It never looks into
   `node_modules`, `venv` or `__pycache__`, nor into a hidden folder whose name starts with a dot. A folder with neither
   a marker file nor a project sub-folder is not recognised.
3. **The package manager.** The project folders are read in order, and the first one that tells a manager decides it.
   Inside a folder, the first rule that applies wins:
   - a lock file: `uv.lock` for `uv`, `poetry.lock` for `poetry`, `pdm.lock` for `pdm`, `Pipfile.lock` for `pipenv`;
   - a `[tool.uv]`, `[tool.poetry]` or `[tool.pdm]` table of its `pyproject.toml`, in that order;
   - a `Pipfile`, which tells `pipenv`, then a `requirements.txt`, which tells `pip`.

   When no rule applies, the manager is unknown and the result carries `None`. A `pyproject.toml` that cannot be read
   is logged as a warning and counts as a file with no tool table.

## 🧹 Linter

[`PythonLinter`](linter/linter.py) names the configuration files of the Python tools and reads the rules they set. It
holds one reader per tool and gives every reader the file names it accepts, so a file is read by each reader that
accepts its name:

| Reader | Files it reads | What it reads | Key, tool and command given |
| --- | --- | --- | --- |
| [`RuffSettingReader`](linter/ruff/ruff.py) | `pyproject.toml` (table `tool.ruff`), `ruff.toml`, `.ruff.toml` | The `line-length`, and each rule family listed in `select` or `extend-select`, under `lint` and at the top level | `uv run ruff check`, tool `ruff` |
| [`MypySettingReader`](linter/mypy/mypy.py) | `pyproject.toml` (table `tool.mypy`), `mypy.ini`, `.mypy.ini`, `setup.cfg` (section `mypy`) | Reads `strict`, and the fixed `MypySettingReader.CHECKS` booleans that are on | `uv run mypy`, tool `mypy` |
| [`EditorConfigSettingReader`](linter/editorconfig/editorconfig.py) | `.editorconfig` | The `max_line_length` of a section | No command, tool `editorconfig` |

- **Each setting cites its file and line.** [`KeyLines`](linter/source/source.py) finds the line of a key, bare, quoted
  or dotted, under the table or section that holds it, so a setting names the line that makes it (BR-F2-02). When a key
  is not found, the line is `1`.
- **A value that looks like a secret is shown by its key.** The text of a setting replaces a value that
  `SecretText` flags with the key that holds it.
- **A file that cannot be parsed is refused.** A TOML error gives its line, and an unreadable file raises
  `SELanguagePackSettingsUnreadableError`, naming the file and the line.
- **A name without a reader is refused, never skipped.** `pytest.ini` matches a pattern but has no reader yet, so
  `read_settings` raises `SELanguagePackSettingsUnsupportedError`, so the caller is told rather than losing the rules
  silently.
- **A reader for a new tool needs no change to the engine.** The engine calls the pack's `config_files` and
  `read_settings` only. Adding a tool is a reader of this pack, which is how a language is added without changing the
  engine (REQ-T02-01).

## 🧩 The pack class

[`PythonPack`](python.py) subclasses [`LanguagePack`](../pack.py). Its constructor builds a `PackRuleCatalog` on its own
folder. It keeps no other state, writes nothing, runs nothing and prints nothing.

| Operation | What it does here | Raises |
| --- | --- | --- |
| `describe()` | The id `python`, the name `Python`, the extension `.py`, the interface version, the toolchains `default` and `poetry`, and the comment style `#` for `.py` and `.toml` | |
| `recognise(folder)` | Recognises the Python projects of a folder from their marker files, writing nothing: the project folders and the package manager, or `None`. See [Recognition](#-recognition) | |
| `skeleton(config, folders)` | The files of the `default` toolchain, through `toolchain_skeleton` | |
| `toolchain_skeleton(config, folders, toolchain)` | Per folder, in order: `pyproject.toml`, `src/<package>/__init__.py`, `tests/test_project.py`, then the files of the convention suite. A folder `.` writes at the project root, another folder is the prefix of every target | `SELanguagePackToolchainUnknownError`, `SELanguagePackTargetOutsideError` |
| `commands(toolchain)` | The five commands in the order install, format, lint, typecheck, test, all run in the project root. Install, typecheck and test are heavy | `SELanguagePackToolchainUnknownError` |
| `scan(path, source)` | The code items of one file, through `PythonCodeItemScanner.items_of`, described in [the code scanner](#the-code-scanner) | |
| `ci_steps(config)` | The four CI steps of the selected toolchain, through `commands`: install, lint, typecheck and test, with the tool versions of the toolchain. See [the CI steps](#the-ci-steps) | `SELanguagePackToolchainUnknownError` |
| `config_files()` | The name patterns of the linter's files, `pyproject.toml`, `ruff.toml`, `.ruff.toml`, `mypy.ini`, `.mypy.ini`, `setup.cfg`, `.editorconfig` and `pytest.ini`, through `PythonLinter`. See [Linter](#-linter) | |
| `read_settings(file)` | The settings of a configuration file the linter knows, each with its file, line and command, through `PythonLinter`. A name no pattern matches gives nothing. See [Linter](#-linter) | `SELanguagePackSettingsUnreadableError`, `SELanguagePackSettingsUnsupportedError` |
| `checks(changed_paths)`, `hook_commands(path)`, `agent_instructions(kind)` | An empty list: they come with the later phases named in the status above. Nothing in `src/` calls `checks` or `hook_commands`: the hooks run from `pack.python.hook-set` of `app.yaml` | |
| `rules()` | The forty rules of the `pack.python.rules` section of [`app.yaml`](../../../conf/app.yaml), through `PackRuleCatalog` | `SEPackRuleInvalidName`, `SEPackRuleInvalidStatement`, `SEPackRuleInvalidEnforcers` |
| `package_name(config)` | The package folder: the project name in lower case, each run of characters outside `a-z0-9` as one underscore, `project` when nothing is left, `project_` before a name that starts with a digit, and a trailing `_` after a Python keyword | |
| `template_path(template)` | The path of one template in `conf/templates/pack/python/`, without reading it | |

The same toolchain is chosen in the skeleton and in the commands, but by two tables: an unknown toolchain is refused by
`toolchain_skeleton` against the `pyproject` templates, and by `commands` against the command lines.

### The code scanner

[`PythonCodeItemScanner`](code/item/scanner.py) finds the code items of a Python file on its syntax tree, with the
standard `ast` module. The file is parsed, never run, so nothing of the scanned code is imported. A path that does not
end in `.py` gives no item.

| Kind | Found as | Forms it recognises | Name of the item |
| --- | --- | --- | --- |
| `route` | A method decorator of a function | `@x.get`, `post`, `put`, `patch`, `delete`, `options` or `head` with a literal path; `@x.api_route(path, methods=[...])`, which is `GET` when no methods are listed; `@x.websocket(path)` | `GET /api/items`, or `WEBSOCKET /ws`, with the literal prefix of its router |
| `job` | A decorator of a function | The last name of `cron`, `job`, `periodic_task`, `scheduled_job`, `shared_task` or `task`, bare or called | The name of the function |
| `event` | A class | A base whose last name ends with `Event` | The name of the class |
| `state` | A member of an enumeration | A class whose name ends with `State` or `Status` and that has a base `Enum`, `StrEnum` or `IntEnum`; each assigned name that does not start with `_` | `Class.MEMBER` |
| `gap` | The file itself | A file that cannot be parsed | The path of the file |

- **The prefix of a router.** `router = APIRouter(prefix="/api")`, with a literal prefix, puts `/api` before the paths
  of the routes that `router` decorates. The assignment is read in the same file only.
- **Sorted.** The items of a file come sorted by line, then by name.

**What the scanner does not see:**

- a path that is not a string literal, such as an f-string, a variable or a concatenation: the route is left out;
- an `api_route` whose `methods` is not a literal list, tuple or set: the route is left out;
- a router whose prefix is not a literal, or which is declared in another file: its routes show without the prefix;
- routes added at run time, such as `include_router`, `add_api_route`, a factory or a loop: no item;
- a decorator or a class that the forms above do not name.

**A file that cannot be parsed** gives one `gap` item, at the line of the syntax error (line 1 when there is none), and
the other items of the file are not reported. The scanner logs a warning, `Cannot parse <file> at line <n>: <error>`,
and raises nothing, so the rest of the project is still scanned.

### The page routes and screens

[`PythonRouteScanner`](route/route.py) finds the routes of a Python file that serve a page, on the same syntax tree as
the code scanner. It is the route scanner of the screen step of `adopt` (T7.08,
[UC-F10-06](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md)).

- **FastAPI and Starlette.** A function decorated with `get` or `route` that answers `GET`, and either declares
  `response_class=HTMLResponse` or calls a page function in its body: `TemplateResponse` or `HTMLResponse`.
- **Flask.** A function whose body calls `render_template`.
- **The read is static.** The file is parsed, never run, and a route is kept only with its literal path.

The scanner gives one `ROUTE` item for the route and one `SCREEN` item for the page, each at its file and line.
`PythonCodeItemScanner` ([`code/item/scanner.py`](code/item/scanner.py)) keeps its `routes` scanner and adds the `SCREEN`
items beside the `ROUTE` items it already finds, so that `scan` returns both through the interface of
[I-T02-01](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).
A file that cannot be parsed gives one `gap` item, as in the table above, and the other items of the file are not
reported.

### The tree language

`tree_languages()` declares the one language of the pack: `python`, whose files end in `.py` and `.pyi`, and whose grammar is
the function `language` of the module `tree_sitter_python`. A `structure` rule may query Python files with it. The list
is a constant of the pack, `TREE_LANGUAGES`, and a new list is returned on each call.

### The importers

[`PythonImporterScanner`](importer/importer.py) is the pack's reading of the importers of each public name, the optional
[`ImporterScanner`](../importer.py) interface of a language pack. It reads the files of a tree with the standard `ast`
module, never imports them, and answers for each name that the files of the given paths define: the files of the tree
that import it, by their paths relative to the tree. Only a class or a function at module level is public, and a name
with a leading underscore is never listed.

It reads only `from <module> import <name>` among the module-level statements and their `if` and `try` blocks. A name
a package's `__init__.py` re-exports is followed to the file that defines it. The folders `__pycache__`, `build`,
`dist`, `node_modules` and `venv`, and every hidden folder, are not read, and a file that cannot be read or parsed
defines and imports nothing. A name whose dotted form is no `NameImporters` name, such as one in a hyphenated folder,
is not listed. When two files share a module name, each is listed with the importers of that module.

This scanner is the one the engine uses for REQ-T06-35 ([REQ-T06-35](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md)). The planner's facts ([`PlannerFacts`](../../../module/ticket/plan/fact/fact.py)) list these importers in the `## Importers` section, and the plan check ([`PlanImporters`](../../../module/ticket/plan/importer/importer.py)) compares the `changes` of the plan with them, so that every file importing a changed public name has an owner task. The interface is optional: a pack without it lists no importers, and the engine is then told so in the facts (see [the orchestrator](../../../engine/orchestrator/README.md)).

### The CI steps

`ci_steps(config)` gives the CI steps of the selected toolchain, and the pipeline of the Git host is rendered from them
by [`PipelineRender`](../../../module/setup/generation/pipeline/render.py). Each step is one command of
`commands(toolchain)`, in this order, all run in the project root:

| Step | `default` (uv) | `poetry` | Tool versions (`default`, `poetry`) |
| --- | --- | --- | --- |
| install | `uv sync` | `poetry install` | `python` 3.11 and `uv` 0.12, or `python` 3.11 and `poetry` 2 |
| lint | `uv run ruff check` | `poetry run ruff check` | the same versions |
| typecheck | `uv run mypy` | `poetry run mypy` | the same versions |
| test | `uv run pytest` | `poetry run pytest` | the same versions |

- **Format is not a CI step.** `ruff format` rewrites the files, so a CI step would change the code rather than check it,
  and its result would be lost with the job. The formatting of an edited file is done at once by the hooks (UC-F7-04),
  and `ruff check` is the lint step that fails a pipeline.
- **One job per folder.** The pack's steps make one job, with the id `python` for the first folder of the pack, and
  `python-2`, `python-3`... for the others. Each job names the pack as its name.
- **The tools of a job come from its steps.** The tools are listed once each, in order of appearance, with the first
  version given. Each step holds its tool versions as a list of `TextEntry` models (a tool and its version), in the order
  of `TOOL_VERSIONS`, and the rendered pipelines keep the same shape. `python` comes before `uv`, or `python` before `poetry`, so the image of a GitLab or Bitbucket job is
  `python:3.11`. On GitHub the image is not used: the job runs on `ubuntu-latest` and sets the tools up with its
  `tool/` parts (`actions/setup-python`, `astral-sh/setup-uv` or `pipx install poetry`).
- **Tool versions are the pack's, not the host's.** A host renders a tool only through its own template, so a tool with
  no part on a host (`python` has none on GitLab, which uses its image) is logged as a warning and left out.
- **Adding a version** means changing `TOOL_VERSIONS` in [`python.py`](python.py), which is this pack's change, and no
  change to the engine.

## 🗃️ Data models and migrations

The pack answers the optional operation `code_models(path, source)` of the [`LanguagePack`](../pack.py) interface
([BR-F4-12](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md)),
with two readers, one per kind of data model. Both read the syntax tree of a `.py` file and never run it: nothing of the
scanned code is imported. A file that is not Python gives an empty list.

- [`PythonModelReader`](code/model/model.py) finds a **model** (`CodeModelKind.MODEL`): a class whose base is one of
  `BaseModel`, `SQLModel`, `DeclarativeBase` or `Base`, or which carries the `dataclass` decorator. Its fields are, in
  source order, its annotated attributes other than `ClassVar` ones, and the names assigned by a `Column` or
  `mapped_column` call. A field whose name starts with an underscore is left out.
- [`PythonMigrationReader`](code/migration/migration.py) finds a **migration** (`CodeModelKind.MIGRATION`): a call to
  `create_table` or `add_column` whose first argument is a string literal, the table name. `create_table` takes the
  named `Column` arguments that follow it, and `add_column` takes only the first one. A call with no table name or no
  named column is left out.

Both return `CodeModel` values of the [`code/model/`](../../../model/extension/pack/code/model/) model, the models first and
then the migrations. A class or a call that is not one of these is left out, and nothing is guessed from a name alone.

## 📏 Rules and convention suite

The pack enforces forty rules, the conventions of SimpleERP's `AGENT.md` that apply to any Python project. They are
listed in the `pack.python.rules` section of [`app.yaml`](../../../conf/app.yaml), one entry per rule with its `name`, its `statement` and its `enforcers`, the path of its scanner. The family is the folder of that path.
Each rule has three parts in the generated project:

| Part | Where, in a generated project | Holds |
| --- | --- | --- |
| Scanner | `tests/convention/scanner/<family>/<rule>.py` | The check that reads every Python file of `src/` and `tests/` and names each break |
| Broken fixture | `tests/convention/fixtures/<rule>/` | A small tree that breaks the rule exactly once, so the scanner is proven to fail |
| Shared base and catalogue | `tests/convention/base/scanner.py` and `tests/convention/catalog/catalog.py` | `RuleScanner`, the base of every scanner, and `RuleCatalog`, which lists them |

The two tests of the suite, `test_conventions.py` and `test_fixtures.py`, run every scanner on the project and every
scanner on its broken fixture. The families of the rules and their number are:

| Family | Rules | Examples |
| --- | --- | --- |
| `shape` | 3 | `one-class-per-file`, `files-per-folder`, `module-level-code` |
| `enumeration` | 5 | `enum-placement`, `enum-order`, `enum-unique`, `enum-tests`, `enum-folder` |
| `name` | 1 | `unit-names` |
| `exception` | 3 | `exception-names`, `exception-shape`, `exception-exports` |
| `banner` | 5 | `internal-helper-names`, `banner-order`, `banner-shape`, `banner-names`, `async-after-sync` |
| `importing` | 3 | `future-import`, `import-groups`, `import-placement` |
| `annotation` | 4 | `union-pipe`, `any-object`, `builtin-generics`, `unannotated` |
| `docstring` | 4 | `missing-docstring`, `docstring-sections`, `docstring-completeness`, `attribute-docs` |
| `log` | 5 | `logger-argument`, `logger-not-passed`, `lazy-log`, `raise-log`, `silent-function` |
| `message` | 1 | `message-lines` |
| `prose` | 1 | `british-english` |
| `style` | 5 | `file-encoding`, `except-name`, `em-dash`, `print-call`, `pytest-files` |

The total is forty.

**Left out as specific to Harness-Scaffold.** Sixteen rules of `AGENT.md` describe the engine's own layout and are not
written into a project. They are not in the `pack.python.rules` section:

- **Entity and sibling layout:** `one-class-per-entity`, `entity-folders`, `sibling-folders`, `folder-names`,
  `kebab-case-values` and `kebab-case-files`, which follow SimpleERP's one-folder-per-entity and kebab-case rules (D38);
- **Engine shape:** `no-classmethod`, which bans `@classmethod` in `src/hscaffold/` (D37);
- **Lifecycle and factories:** `runnable-lifecycle`, `task-node`, `runnable-factory` and `process-runnable`, which apply
  to the runnables of `hscaffold.runnables`;
- **Command line:** `command-line-library`, `sys-argv` and `command-logic`, which keep Typer in `src/hscaffold/command/`;
- **Layers:** `pack-adapter-imports` and `layer-imports`, which keep the layers of the engine apart (D37).

A project that wants any of them writes its own rule (BR-F7-07), with its own scanner.

The suite is run with `uv run pytest tests/convention` in the generated project. The two tests fail with the rule's
name, its title and the file and line of each break (UC-F7-03).

## 🧱 Templates

Every template is a `.tpl` file of [`conf/templates/pack/python/`](../../../conf/templates/pack/python). The pack lists the files; the engine writes them.

### The project files

| Template | Written as | Holds |
| --- | --- | --- |
| [`pyproject-default.toml.tpl`](../../../conf/templates/pack/python/pyproject-default.toml.tpl) | `pyproject.toml`, toolchain `default` | A uv project: the dependency group `dev` with mypy, pytest and ruff, ruff with line length 120 and the rules `E F I W B UP`, mypy strict on `src` and `tests`, and pytest on `tests` with `.` and `src` on its path |
| [`pyproject-poetry.toml.tpl`](../../../conf/templates/pack/python/pyproject-poetry.toml.tpl) | `pyproject.toml`, toolchain `poetry` | The same tools and settings, declared in `[tool.poetry.group.dev.dependencies]`, with `package-mode = false` |
| [`package-init.py.tpl`](../../../conf/templates/pack/python/package-init.py.tpl) | `src/<package>/__init__.py` | An empty package with a one-line docstring |
| [`test-project.py.tpl`](../../../conf/templates/pack/python/test-project.py.tpl) | `tests/test_project.py` | `TestProject`, one test that passes, so that the five commands run on a fresh project |

### The convention suite

[`conf/templates/pack/python/convention/`](../../../conf/templates/pack/python/convention) is written to `tests/convention/` of each project folder. A target
loses its `.tpl`, and a name ending in `.py` or `.py.txt` has its dashes written as underscores, so `except-name.py.tpl`
becomes `except_name.py` and `--init--.py.txt.tpl` becomes `__init__.py.txt`. A broken fixture is kept as `.py.txt`, so
that no tool reads it as code, and `test_fixtures.py` copies it as `.py` into a temporary folder.

| Template | Written as | Holds |
| --- | --- | --- |
| [`test-conventions.py.tpl`](../../../conf/templates/pack/python/convention/test-conventions.py.tpl) | `test_conventions.py` | `TestConventions`: one test per scanner that the project breaks no rule, and one that rule names are unique |
| [`test-fixtures.py.tpl`](../../../conf/templates/pack/python/convention/test-fixtures.py.tpl) | `test_fixtures.py` | `TestFixtures`: per scanner, a test that its fixture folder exists and holds a file, and a test that the scanner reports exactly one breach on the fixture, in one of its files |
| [`base/scanner.py.tpl`](../../../conf/templates/pack/python/convention/base/scanner.py.tpl) | `base/scanner.py` | `RuleScanner`, the abstract base of every scanner: it lists the Python files of `src/` and `tests/`, skips folders such as `.git`, `.venv`, `node_modules` and caches, parses files, and helpers for names, bases, annotations and functions. A subclass sets `RULE` and `TITLE` and writes `breaches()` |
| [`catalog/catalog.py.tpl`](../../../conf/templates/pack/python/convention/catalog/catalog.py.tpl) | `catalog/catalog.py` | `RuleCatalog`: imports every module below `scanner/` and returns its concrete scanners sorted by rule name, so a new scanner is found by being put in the folder |

### One scanner and one fixture per rule

The scanner of a rule is `conf/templates/pack/python/convention/scanner/<family>/<rule>.py.tpl`, and its broken fixture is below
`conf/templates/pack/python/convention/fixtures/<rule>/`. The fixture breaks the rule exactly once.

| Family | Rule | Scanner, below `scanner/<family>/` | What it enforces | Fixture, below `fixtures/<rule>/` |
| --- | --- | --- | --- | --- |
| `shape` | `one-class-per-file` | `one-class-per-file.py.tpl` | Never more than one class in one file, but a folder's enums.py and a model's grouped exceptions file. | `src/demo/pkg/two-classes.py.txt.tpl` |
| `shape` | `files-per-folder` | `files-per-folder.py.tpl` | At most five Python files in one folder, __init__.py and conftest.py left out. | `src/demo/crowded/f1.py.txt.tpl`, `src/demo/crowded/f2.py.txt.tpl`, `src/demo/crowded/f3.py.txt.tpl`, `src/demo/crowded/f4.py.txt.tpl`, `src/demo/crowded/f5.py.txt.tpl`, `src/demo/crowded/f6.py.txt.tpl` |
| `shape` | `module-level-code` | `module-level-code.py.tpl` | Nothing at module level but the docstring, imports, classes, __all__ and type variables. | `src/demo/pkg/limit.py.txt.tpl` |
| `enumeration` | `enum-placement` | `enum-placement.py.tpl` | An enum is in its folder's enums.py. | `src/demo/pkg/status.py.txt.tpl` |
| `enumeration` | `enum-order` | `enum-order.py.tpl` | The enums of an enums.py are sorted by name. | `src/demo/pkg/enums.py.txt.tpl` |
| `enumeration` | `enum-unique` | `enum-unique.py.tpl` | Every enum has @unique. | `src/demo/pkg/enums.py.txt.tpl` |
| `enumeration` | `enum-tests` | `enum-tests.py.tpl` | Each enums.py is mirrored by a test_enums.py. | `src/demo/pkg/enums.py.txt.tpl` |
| `enumeration` | `enum-folder` | `enum-folder.py.tpl` | No folder is named enums. | `src/demo/enums/--init--.py.txt.tpl` |
| `name` | `unit-names` | `unit-names.py.tpl` | Sizes and durations carry their unit, and bounds are `<FIELD>_MIN` and `<FIELD>_MAX`. | `src/demo/pkg/poller.py.txt.tpl` |
| `exception` | `exception-names` | `exception-names.py.tpl` | Every exception starts with SE. | `src/demo/pkg/exception/bad-errors.py.txt.tpl` |
| `exception` | `exception-shape` | `exception-shape.py.tpl` | Exceptions are grouped in `<model>_exceptions.py` and `<domain>_errors.py`, base class first. | `src/demo/pkg/exception/oops.py.txt.tpl` |
| `exception` | `exception-exports` | `exception-exports.py.tpl` | An exceptions package's __init__.py re-exports every exception in a sorted __all__. | `src/demo/pkg/exception/--init--.py.txt.tpl`, `src/demo/pkg/exception/config-errors.py.txt.tpl` |
| `banner` | `internal-helper-names` | `internal-helper-names.py.tpl` | Every method under the Internal Helpers Methods banner starts with an underscore. | `src/demo/pkg/helper.py.txt.tpl` |
| `banner` | `banner-order` | `banner-order.py.tpl` | The Internal Helpers Methods banner comes before the Publicly Exposed Methods banner. | `src/demo/pkg/helper.py.txt.tpl` |
| `banner` | `banner-shape` | `banner-shape.py.tpl` | Each method banner is a box of 28 #. | `src/demo/pkg/dashed.py.txt.tpl` |
| `banner` | `banner-names` | `banner-names.py.tpl` | Only the two method banners. | `src/demo/pkg/limit.py.txt.tpl` |
| `banner` | `async-after-sync` | `async-after-sync.py.tpl` | Async methods come after the sync ones within each banner section. | `src/demo/pkg/helper.py.txt.tpl` |
| `importing` | `future-import` | `future-import.py.tpl` | `from __future__ import annotations` comes first in every non-empty file. | `src/demo/pkg/plain.py.txt.tpl` |
| `importing` | `import-groups` | `import-groups.py.tpl` | Every import sits under the comment of its own group. | `src/demo/pkg/grouped.py.txt.tpl` |
| `importing` | `import-placement` | `import-placement.py.tpl` | Imports are absolute and at the top of the file, never inside a function. | `src/demo/pkg/nested.py.txt.tpl` |
| `annotation` | `union-pipe` | `union-pipe.py.tpl` | Never a union written with a pipe. | `src/demo/pkg/union.py.txt.tpl` |
| `annotation` | `any-object` | `any-object.py.tpl` | Never Any or object in an annotation, but the forced annotations. | `src/demo/pkg/anything.py.txt.tpl` |
| `annotation` | `builtin-generics` | `builtin-generics.py.tpl` | List, Dict and the others from typing, never list[str]. | `src/demo/pkg/generic.py.txt.tpl` |
| `annotation` | `unannotated` | `unannotated.py.tpl` | Every signature is annotated, -> None included. | `src/demo/pkg/bare.py.txt.tpl` |
| `docstring` | `missing-docstring` | `missing-docstring.py.tpl` | Every class and method of `src/` has a docstring, private ones included. | `src/pkg/plain.py.txt.tpl` |
| `docstring` | `docstring-sections` | `docstring-sections.py.tpl` | After the summary line, only Google sections. | `src/pkg/prose.py.txt.tpl` |
| `docstring` | `docstring-completeness` | `docstring-completeness.py.tpl` | Every parameter in Args:, and Returns: and Raises: where they apply. | `src/pkg/args.py.txt.tpl` |
| `docstring` | `attribute-docs` | `attribute-docs.py.tpl` | Attributes: lists every attribute, constants included. | `src/pkg/order.py.txt.tpl` |
| `log` | `logger-argument` | `logger-argument.py.tpl` | A class that logs takes its logger as its last argument and stores it itself. | `src/pkg/worker.py.txt.tpl` |
| `log` | `logger-not-passed` | `logger-not-passed.py.tpl` | `src/` never passes a logger when it creates a class. | `src/pkg/builder.py.txt.tpl` |
| `log` | `lazy-log` | `lazy-log.py.tpl` | Log calls use lazy arguments, never an f-string. | `src/pkg/eager.py.txt.tpl` |
| `log` | `raise-log` | `raise-log.py.tpl` | Log at ERROR just before each raise. | `src/pkg/raiser.py.txt.tpl` |
| `log` | `silent-function` | `silent-function.py.tpl` | Every function of several statements logs, but the exempt kinds. | `src/pkg/quiet.py.txt.tpl` |
| `message` | `message-lines` | `message-lines.py.tpl` | One sentence per line, the first ending with # noqa: E501. | `src/pkg/order-check.py.txt.tpl` |
| `style` | `file-encoding` | `file-encoding.py.tpl` | Files are opened with encoding="utf-8". | `src/sample/reader.py.txt.tpl` |
| `style` | `except-name` | `except-name.py.tpl` | A caught exception is named `error`. | `src/sample/catcher.py.txt.tpl` |
| `style` | `em-dash` | `em-dash.py.tpl` | No em dash. | `src/sample/dash.py.txt.tpl` |
| `style` | `print-call` | `print-call.py.tpl` | Nothing in `src/` uses `print`. | `src/sample/printer.py.txt.tpl` |
| `style` | `pytest-files` | `pytest-files.py.tpl` | One `Test<Subject>` class per `test_*.py`, and no `__init__.py` in `tests/`. | `tests/--init--.py.txt.tpl` |
| `prose` | `british-english` | `british-english.py.tpl` | Docstrings and comments are in British English. | `src/sample/painter.py.txt.tpl` |

The `files-per-folder` fixture holds six files, one more than the limit, and the
`exception-exports` fixture holds an error file and an `__init__` that does not export it.

## 🧭 Interview fragment

The pack ships the `pack.python.interview` section of [`app.yaml`](../../../conf/app.yaml), its catalogue fragment for the requirements interview. The fragment
only adds to the catalogue of the interview, as [how a language pack adds options](../../../../../docs/specs/02-functional/f11-requirements-interview/question-catalogue.md#how-a-language-pack-adds-options-proposed)
describes: it names an existing topic by its ID and adds options to it, and it never removes a topic, a question or an
option, nor adds a topic. Its content is listed in [E-F11-02, the question catalogue](../../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md):

| Topic | Option the pack adds | Its own option |
| --- | --- | --- |
| `TT-01`, toolchain | `TT-01.2`: uv, ruff, mypy and pytest | the catalogue's own options, which come first |
| `TT-28`, frameworks | `TT-28.1`: FastAPI | the catalogue's own options, which come first |

- **After the catalogue's own.** The pack's options are added after the options the catalogue already holds, so the
  catalogue's order is kept, and the recommended option of a question is still chosen first, as
  [BR-F11-04](../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)
  requires.
- **Only when the pack is chosen.** The options are shown only when the Python pack is chosen for the project. A
  project that uses another language does not see them.
- **Refused when unknown.** A fragment that names a topic the catalogue does not hold is refused when the pack is
  loaded, with the pack, the file and the unknown ID.

The fragment is read by the interview, not by the pack: the pack only ships the section, and the interface it implements is
[I-T02-01, the language pack interface](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md),
with [D3, the language packs](../../../../../docs/specs/06-decisions/product/d3-language-packs.md) as the decision behind them.

## 🪝 Hooks

The pack declares its hooks as data, in the `pack.python.hook-set` section of [`app.yaml`](../../../conf/app.yaml). The engine
reads that section, so adding a hook to Python needs no change to the engine (REQ-T02-01). The hook set is catalogued
once for every AI coding tool, and run through `hscaffold hook <name>` (REQ-T13-01).

| Kind | Name | Pattern on the path | Command | Files it needs | Cost class |
| --- | --- | --- | --- | --- | --- |
| Formatter | `ruff format` | `\.py$` | `uv run ruff format {file}` | None | Not applicable |
| Check | `ruff check` | `\.py$` | `uv run ruff check {files}` | `pyproject.toml` | Light |
| Check | `ruff format check` | `\.py$` | `uv run ruff format --check {files}` | `pyproject.toml` | Light |
| Check | `mypy` | `\.py$` | `uv run mypy {files}` | `pyproject.toml` | Heavy |
| Check | `pytest collect` | `(^|/)tests/.+\.py$` | `uv run pytest --collect-only -q {files}` | `pyproject.toml` | Heavy |

How the hooks run:

1. **The formatter runs on the edited file only.** The `format-edited` hook (the tool's `PostToolUse` event) takes the
   first formatter, across the hook sets of all installed packs, whose pattern is found in the path. For `.py` that is
   `ruff format`. It needs no file, so a folder that is not a uv project is formatted too, with ruff's defaults and the
   `ruff` found on the path. It runs the command on that one file, for at most 120 seconds. A failure or a timeout
   leaves the file as it was (UC-F7-04, main flow 2 to 3). The Git `pre-commit` hook runs the same formatter on each
   staged file.
2. **The checks run when a worker stops.** The `check-touched` hook (the `SubagentStop` event) acts only in a linked Git
   worktree. It lists the worker's changed files, matches each check's pattern against them, and runs `ruff check`
   and `ruff format --check` on the matching files, at the top of the worktree, for at most 300 seconds each.
   Failures go back to the worker, at most `rules.hooks.max-fix-rounds` times (default 2), then the verifier decides.
3. **The heavy checks are left to the verifier.** `mypy` and `pytest collect` are heavy, so the hook never runs them. It
   adds the note `<name> left to the verifier: no heavy-work slot for hooks.` (UC-F7-04, alternative 6b).
4. **A missing `needs` file is a note.** When a check's `pyproject.toml` is missing, the hook adds the note
   `<name> skipped: pyproject.toml is missing.` and runs nothing for that check, heavy or not, since this test comes
   first (BR-F7-03).
5. **A missing `uv` is a note, and any other failure is reported.** When `uv` cannot be started, the hook adds the note
   `uv is not installed, <name> was not run.` (`<name> timed out after 300 s.` after a timeout). A tool that `uv` cannot
   start, such as `ruff` missing from the project environment, makes the command exit non-zero, and the hook reports
   that failure to the worker.

The `{file}` item of the formatter is replaced by the edited path, and the `{files}` items of the checks by the matched
paths. The command is a list of arguments run in the project root, never a shell line.

## 📦 Release

A release writes its version into each Python project, builds the project's distributions and, when the artefact names
an index, publishes them ([BR-F6-11](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md),
[REQ-T02-07](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)).
The pack answers the two optional operations of [I-T02-01](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md):

| Operation | What it returns |
| --- | --- |
| `release_version(version, folders)` | One `uv version <version>` step per folder, in the order of the folders. |
| `release_artefacts(config)` | One package artefact per `package` entry of `release.artefacts` that names the `python` pack, built in its folder. |

```mermaid
flowchart LR
    Release[Release at version X] --> Version["uv version X, per folder"]
    Version --> Build["uv build --out-dir dist"]
    Build --> Files["dist/*.tar.gz and dist/*.whl"]
    Files --> Choice{"publish-to set?"}
    Choice -->|yes| Publish["uv publish --publish-url publish-to"]
    Choice -->|no| Kept["kept in dist, not published"]
```

The steps run in this order:

1. **Version.** `release_version()` returns `uv version <version>` in each folder that holds a project, so that the
   manifest of every package carries the release's version.
2. **Build.** Each artefact runs `uv build --out-dir dist` in its `folder`. The files it makes are `dist/*.tar.gz` and
   `dist/*.whl`, which the engine collects with the artefact.
3. **Publish.** An artefact with a `publish-to` index publishes its files with
   `uv publish --publish-url <publish-to>`. An artefact without one is built and left in `dist/`. Its
   `credential_key` is the name of the host's secret, never the secret itself.

A Python artefact of `harness.yaml` looks like this:

```yaml
release:
  artefacts:
    - name: harness-scaffold
      kind: package
      pack: python
      folder: .
      publish-to: https://pypi.example.org/simple/
      credential-key: PYPI_TOKEN
```

## 🕸️ Code graph

![graphify graph of python](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its most connected nodes are `PythonPack`, which holds every
operation of the pack, `PythonSettingReader`, the base of the linter's readers, and `PythonCodeItemScanner`, which reads
the code items of a file. `PythonLinter` and its three readers, `RuffSettingReader`, `MypySettingReader` and
`EditorConfigSettingReader`, form the linter's part of the graph.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/pack/python
```

## 📁 Structure

```text
python/
├── .graphify/                      # The code graph and its report
├── README.md                       # This page
├── __init__.py                     # Empty: the package of the pack
├── python.py                       # PythonPack: the toolchains, the skeleton, the commands and the rules
├── recognition/                    # PythonRecogniser: the Python projects of a folder and their package manager
├── linter/                         # PythonLinter: the configuration files of the tools and their settings
│   ├── linter.py                   # PythonLinter: the patterns, the readers and read_settings
│   ├── reader.py                   # PythonSettingReader: the base of the readers, shared file helpers
│   ├── ruff/ruff.py                # RuffSettingReader: line length and rule families
│   ├── mypy/mypy.py                # MypySettingReader: the options of the mypy table or section
│   ├── editorconfig/editorconfig.py # EditorConfigSettingReader: the line length of .editorconfig
│   └── source/source.py            # KeyLines: the line of each key of a TOML or INI file
├── code/                           # PythonCodeItemScanner: the code items of a Python file
├── importer/importer.py            # PythonImporterScanner: the importers of each public name of a tree
│   ├── model/model.py              # PythonModelReader: the data models of a Python file
│   └── migration/migration.py      # PythonMigrationReader: the columns a migration adds
└── (src/hscaffold/conf/)           # Shipped with the engine, beside this folder's parent
    ├── app.yaml                    # pack.python: the hook set, the interview fragment and the rules
    └── templates/pack/python/      # The files a skeleton is made of
        ├── package-init.py.tpl         # The package's __init__.py
        ├── pyproject-default.toml.tpl  # uv, ruff, mypy and pytest
        ├── pyproject-poetry.toml.tpl   # The Poetry variant
        ├── test-project.py.tpl         # The first test
        └── convention/                 # The convention suite, written into tests/convention/
            ├── base/                   # RuleScanner, the base of the scanners
            ├── catalog/                # RuleCatalog, the list of the scanners
            ├── fixtures/               # One broken fixture per rule
            └── scanner/                # One scanner per rule, in twelve families
```

## ✅ Testing

The tests live in [`tests/extension/pack/python/`](../../../../../tests/extension/pack/python), mirroring this folder:

- `test_description.py` checks the description and its toolchains.
- `test_skeleton.py` checks the files listed for each toolchain, and the package name.
- `test_commands.py` checks the ten command lines and the refusal of an undeclared toolchain.
- `test_generated_project.py` generates a project from the templates and runs its commands in it.
- `test_other_operations.py` checks that the operations of later phases answer nothing yet.
- [`rule/`](../../../../../tests/extension/pack/python/rule) checks the catalogue of rules and the convention suite that is written.

The `poetry` cases of `test_generated_project.py` skip when Poetry is not installed locally. CI installs Poetry, so
they run there.

```bash
uv run pytest tests/extension/pack/python -n 2
```

## 📖 Related documentation

- [t02-language-packs](../../../../../docs/specs/03-technical/t02-language-packs/README.md): the specification of the packs.
- [UC-F7-03, run the convention tests of the language packs](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md)
  and [BR-F7-05, language rules come from the language packs](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md).
- [D21, the Python pack's rules are SimpleERP's `AGENT.md`](../../../../../docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md).
- [The question catalogue](../../../../../docs/specs/02-functional/f11-requirements-interview/question-catalogue.md), which the
  fragment extends, and [E-F11-02](../../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md).
- [The repository layout](../../../../../docs/specs/03-technical/repository-layout.md): where the packs sit.
- [The language pack interface](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
  and the base class `LanguagePack` in [`../pack.py`](../pack.py).
- [The packs folder](../README.md), which holds this pack and the TypeScript pack.

<p align="center">
  <sub>Harness-Scaffold, Python language pack · Apache-2.0</sub>
</p>
