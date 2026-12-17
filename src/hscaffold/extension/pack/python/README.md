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
> their convention suite, and is registered as an entry point. Its other operations (recognition, checks, hooks, CI
> steps, settings, agent instructions and scans) answer nothing yet: they are filled from P2 of the
> [roadmap](../../../../../docs/specs/00-vision/roadmap/README.md) on, with the language packs of
> [t02-language-packs](../../../../../docs/specs/03-technical/t02-language-packs/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [📏 Rules and convention suite](#-rules-and-convention-suite)
- [🧭 Interview fragment](#-interview-fragment)
- [🪝 Hooks](#-hooks)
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
| The language pack interface the pack implements | [I-T02-01](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) |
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
- **Nothing is written without a plan.** The skeleton is only listed. The engine decides what to write, and the pack
  only says which files a Python project needs (I-T02-01).
- **Edited Python code is formatted at once.** Each edit of a `.py` file is formatted with `ruff format`, so that style
  never reaches the person's review (UC-F7-04).
- **Light checks come back to the worker, heavy ones to the verifier.** Ruff's lint and format checks run when a worker
  stops, and at most twice for each task. Mypy and the test collection are heavy and are left to the verifier's done
  check, so a worker is not held up by a slow run (UC-F7-04, [Hooks](#-hooks)).
- **A missing tool never fails a task.** When `ruff` or the project's `pyproject.toml` is missing, the hook reports it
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
    pack --> rules["rules(): PythonRuleCatalog"]
    pack --> hooks["hook/hook-set.yaml: one formatter, four checks"]
    skel --> tpl["templates/: pyproject, package __init__, first test"]
    skel --> conv["templates/convention/: scanners, fixtures, two tests"]
    rules --> yaml["rule/rules.yaml: forty rules"]
    tpl --> project["Generated project: pyproject.toml, src/<package>/, tests/test_project.py"]
    conv --> suite["Generated project: tests/convention/"]
    cmds --> toolchain["install, format, lint, typecheck, test"]
    toolchain --> project
```

1. **The pack is found by its entry point.** `pyproject.toml` registers `PythonPack` in the group
   `hscaffold.language_packs` under the name `python`, so the engine loads it without importing the pack by name
   ([`python.py`](python.py)).
2. **The pack describes itself.** `describe()` returns its id `python`, its name, the extension `.py`, the interface
   version, its toolchains, `default` first, then `poetry`, and the comment style of its files, `#` for `.py` and
   `.toml` ([`python.py`](python.py)).
3. **The skeleton is listed, never written.** `skeleton()` uses the default toolchain. `toolchain_skeleton()` checks
   that each folder is a relative path, derives the package name and lists, per folder, `pyproject.toml`,
   `src/<package>/__init__.py` and `tests/test_project.py`, then the files of the convention suite. The package name comes
   from `package_name()`, which lower-cases the project name, replaces each run of other characters with one underscore,
   and adds a prefix or a suffix when the name starts with a digit or is a Python keyword.
4. **The templates give the content.** Each file names its template in the [`templates/`](templates) folder:
   [`pyproject-default.toml.tpl`](templates/pyproject-default.toml.tpl) or
   [`pyproject-poetry.toml.tpl`](templates/pyproject-poetry.toml.tpl) for the `pyproject.toml`,
   [`package-init.py.tpl`](templates/package-init.py.tpl) for the package, and
   [`test-project.py.tpl`](templates/test-project.py.tpl) for the first test. `template_path()` gives their path
   without reading them. The `[project] name` is the fixed `generated-project`, since neither toolchain builds the
   project and a free project name is no valid distribution name; the package folder keeps the derived name.
5. **The commands are listed per toolchain.** `commands(toolchain)` returns the five commands of the toolchain, in the
   order install, format, lint, typecheck and test. `install`, `typecheck` and `test` are heavy work, the others light,
   and every command runs in the project root. An undeclared toolchain raises `SELanguagePackToolchainUnknownError`,
   which names the declared ones ([`python.py`](python.py)).
6. **The rules are read from their catalogue.** `rules()` hands the call to `PythonRuleCatalog`, which reads
   [`rule/rules.yaml`](rule/rules.yaml) and gives one rule per entry, each enforced by its scanner in the generated
   `tests/convention/scanner/` folder ([`rule/catalog.py`](rule/catalog.py)).
7. **The convention suite is written beside the project.** `PythonRuleCatalog.files()` lists the templates of the
   [`templates/convention/`](templates/convention) folder and names each target below `tests/convention/`. Nothing is
   written by the pack: the engine writes the listed files.

The commands of each toolchain:

| Command | `default` (uv) | `poetry` |
| --- | --- | --- |
| install | `uv sync` | `poetry install` |
| format | `uv run ruff format` | `poetry run ruff format` |
| lint | `uv run ruff check` | `poetry run ruff check` |
| typecheck | `uv run mypy` | `poetry run mypy` |
| test | `uv run pytest` | `poetry run pytest` |

The other operations (`recognise`, `checks`, `hook_commands`, `ci_steps`, `config_files`, `read_settings`,
`agent_instructions` and `scan`) answer nothing yet, and the phases that fill them are named in the status above.

## 📏 Rules and convention suite

The pack enforces forty rules, the conventions of SimpleERP's `AGENT.md` that apply to any Python project. They are
listed in [`rule/rules.yaml`](rule/rules.yaml), one entry per rule with its `name`, its `family` and its `statement`.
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
written into a project. They are not in `rules.yaml`:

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

## 🧭 Interview fragment

The pack ships [`interview.yaml`](interview.yaml), its catalogue fragment for the requirements interview. The fragment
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

The fragment is read by the interview, not by the pack: the pack only ships the file, and the interface it implements is
[I-T02-01, the language pack interface](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md),
with [D3, the language packs](../../../../../docs/specs/06-decisions/product/d3-language-packs.md) as the decision behind them.

## 🪝 Hooks

The pack declares its hooks as data, in [`hook/hook-set.yaml`](hook/hook-set.yaml), beside its module. The engine
reads that file, so adding a hook to Python needs no change to the engine (REQ-T02-01). The hook set is catalogued
once for every AI coding tool, and run through `hscaffold hook <name>` (REQ-T13-01).

| Kind | Name | Pattern on the path | Command | Files it needs | Cost class |
| --- | --- | --- | --- | --- | --- |
| Formatter | `ruff format` | `\.py$` | `uv run ruff format {file}` | `pyproject.toml` | Not applicable |
| Check | `ruff check` | `\.py$` | `uv run ruff check {files}` | `pyproject.toml` | Light |
| Check | `ruff format check` | `\.py$` | `uv run ruff format --check {files}` | `pyproject.toml` | Light |
| Check | `mypy` | `\.py$` | `uv run mypy {files}` | `pyproject.toml` | Heavy |
| Check | `pytest collect` | `(^|/)tests/.+\.py$` | `uv run pytest --collect-only -q {files}` | `pyproject.toml` | Heavy |

How the hooks run:

1. **The formatter runs on the edited file only.** The `format-edited` hook finds the formatter whose pattern matches the
   path, checks that `pyproject.toml` exists, and runs `ruff format` on that one file (UC-F7-04, main flow 2 to 3).
2. **The light checks run when a worker stops.** The `check-touched` hook matches each check's pattern against the
   worker's changed paths, and runs `ruff check` and `ruff format --check` on the matching files, in the worker's own
   worktree. Their failures go back to the worker, which fixes them, at most twice (`rules.hooks.max-fix-rounds`).
3. **The heavy checks are left to the verifier.** `mypy` and `pytest collect` are heavy, so the hook never runs them. It
   adds the note `<name> left to the verifier: no heavy-work slot for hooks.` and the verifier's done check runs them
   (UC-F7-04, alternative 6b).
4. **A missing `needs` file is a note.** When `pyproject.toml` is missing, the hook adds the note
   `<name> skipped: pyproject.toml is missing.` and runs nothing for that check (BR-F7-03).
5. **A missing `uv` is a note, and any other failure is reported.** When `uv` is not installed, the hook adds the note
   `uv is not installed, <name> was not run.` A tool that `uv` cannot start, such as `ruff` missing from the project
   environment, makes the command exit non-zero, and the hook reports that failure to the worker.

The `{file}` item of the formatter is replaced by the edited path, and the `{files}` items of the checks by the matched
paths. The command is a list of arguments run in the project root, never a shell line.

## 🕸️ Code graph

![graphify graph of python](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected node is `PythonPack`, which holds
every operation of the pack; `PythonRuleCatalog` reads the rules and lists the convention suite. The
[graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/pack/python
```

## 📁 Structure

```text
python/
├── .graphify/                      # The code graph and its report
├── README.md                       # This page
├── __init__.py                     # Empty: the package of the pack
├── interview.yaml                  # The pack's options for the requirements interview
├── python.py                       # PythonPack: the toolchains, the skeleton, the commands and the rules
├── hook/                           # The hooks of the pack
│   └── hook-set.yaml               # One formatter and four checks: pattern, command, needs, cost class
├── rule/                           # The rules of the pack
│   ├── __init__.py                 # Empty: the package of the rules
│   ├── catalog.py                  # PythonRuleCatalog: reads the rules, lists the convention suite
│   └── rules.yaml                  # The forty rules: name, family and statement
└── templates/                      # The files a skeleton is made of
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
