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
  engine the <b>skeleton</b> of a project and the <b>commands</b> of its toolchain, and nothing is written by it yet.
</p>

> [!NOTE]
> **Status:** the pack declares its two toolchains, lists the skeleton and the commands, and is registered as an
> entry point. Its other operations (recognition, checks, hooks, CI steps, settings, rules, instructions and scans)
> answer nothing yet: they are filled from P2 of the [roadmap](../../../../docs/specs/00-vision/roadmap/README.md) on,
> with the language packs of [t02-language-packs](../../../../docs/specs/03-technical/t02-language-packs/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🧭 Interview fragment](#-interview-fragment)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The Python pack is one of the language packs of the engine. It is the pack that a project chooses when its code is
Python, and it is used by `hscaffold init` once P2 brings it. It lives in `src/hscaffold/packs/python/`, under the
`packs/` layer of [the repository layout](../../../../docs/specs/03-technical/repository-layout.md), and it imports
only the engine's own models and its base class, `LanguagePack`. No other pack or adapter is imported from here.

| Delivers | Specification |
| --- | --- |
| The Python pack with uv, ruff, mypy and pytest, and the Poetry variant | [REQ-T02-02](../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md) |
| Variants of a pack for other tools (Poetry) | [REQ-T02-05](../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) |
| The language pack interface the pack implements | [I-T02-01](../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) |
| The toolchain is chosen per pack in the wizard | [D39](../../../../docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md) |
| Language packs as a means of supporting several languages | [D3](../../../../docs/specs/06-decisions/product/d3-language-packs.md) |

## 💼 Business logic

- **A project starts with the tools its team expects.** The default toolchain sets up a Python project with uv, and
  its checks run with ruff, mypy and pytest, so that every project the engine creates is built the same way (REQ-T02-02).
- **A team that uses Poetry keeps Poetry.** The `poetry` toolchain offers the same five commands through Poetry, with
  its own `pyproject.toml`, so that the choice of tool is made once, in the wizard, and not forced (REQ-T02-05, D39).
- **An undeclared toolchain is refused.** Asking for a toolchain the pack does not declare stops with an error that
  names the toolchains it does declare, so a typing mistake never produces a half-set project (I-T02-01).
- **Nothing is written without a plan.** The skeleton is only listed. The engine decides what to write, and the pack
  only says which files a Python project needs (I-T02-01).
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
    skel --> tpl["templates/: pyproject, package __init__, first test"]
    tpl --> project["Generated project: pyproject.toml, src/<package>/, tests/test_project.py"]
    cmds --> toolchain["install, format, lint, typecheck, test"]
    toolchain --> project
```

1. **The pack is found by its entry point.** `pyproject.toml` registers `PythonPack` in the group
   `hscaffold.language_packs` under the name `python`, so the engine loads it without importing the pack by name
   ([`python.py`](python.py)).
2. **The pack describes itself.** `describe()` returns its id `python`, its name, the extension `.py`, the interface
   version and its toolchains, `default` first, then `poetry` ([`python.py`](python.py)).
3. **The skeleton is listed, never written.** `skeleton()` uses the default toolchain. `toolchain_skeleton()` checks
   that each folder is a relative path, derives the package name and lists three files per folder: `pyproject.toml`,
   `src/<package>/__init__.py` and `tests/test_project.py` ([`python.py`](python.py)). The package name comes from
   `package_name()`, which lower-cases the project name, replaces each run of other characters with one underscore,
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

The commands of each toolchain:

| Command | `default` (uv) | `poetry` |
| --- | --- | --- |
| install | `uv sync` | `poetry install` |
| format | `uv run ruff format` | `poetry run ruff format` |
| lint | `uv run ruff check` | `poetry run ruff check` |
| typecheck | `uv run mypy` | `poetry run mypy` |
| test | `uv run pytest` | `poetry run pytest` |

The other operations (`recognise`, `checks`, `hook_commands`, `ci_steps`, `config_files`, `read_settings`, `rules`,
`agent_instructions` and `scan`) answer nothing yet, and the phases that fill them are named in the status above.

## 🧭 Interview fragment

The pack ships [`interview.yaml`](interview.yaml), its catalogue fragment for the requirements interview. The fragment
only adds to the catalogue of the interview, as [how a language pack adds options](../../../../docs/specs/02-functional/f11-requirements-interview/question-catalogue.md#how-a-language-pack-adds-options-proposed)
describes: it names an existing topic by its ID and adds options to it, and it never removes a topic, a question or an
option, nor adds a topic. Its content is listed in [E-F11-02, the question catalogue](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md):

| Topic | Option the pack adds | Its own option |
| --- | --- | --- |
| `TT-01`, toolchain | `TT-01.2`: uv, ruff, mypy and pytest | the catalogue's own options, which come first |
| `TT-28`, frameworks | `TT-28.1`: FastAPI | the catalogue's own options, which come first |

- **After the catalogue's own.** The pack's options are added after the options the catalogue already holds, so the
  catalogue's order is kept, and the recommended option of a question is still chosen first, as
  [BR-F11-04](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)
  requires.
- **Only when the pack is chosen.** The options are shown only when the Python pack is chosen for the project. A
  project that uses another language does not see them.
- **Refused when unknown.** A fragment that names a topic the catalogue does not hold is refused when the pack is
  loaded, with the pack, the file and the unknown ID.

The fragment is read by the interview, not by the pack: the pack only ships the file, and the interface it implements is
[I-T02-01, the language pack interface](../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md),
with [D3, the language packs](../../../../docs/specs/06-decisions/product/d3-language-packs.md) as the decision behind them.

## 🕸️ Code graph

![graphify graph of python](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected node is `PythonPack`, which holds
every operation of the pack; the [graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/packs/python
```

## 📁 Structure

```text
python/
├── README.md               # This page
├── __init__.py             # Empty: the package of the pack
├── python.py               # PythonPack: the toolchains, the skeleton and the commands
├── interview.yaml          # The pack's options for the requirements interview
├── templates/              # The files a skeleton is made of
│   ├── pyproject-default.toml.tpl   # uv, ruff, mypy and pytest
│   ├── pyproject-poetry.toml.tpl    # The Poetry variant
│   ├── package-init.py.tpl          # The package's __init__.py
│   └── test-project.py.tpl          # The first test
└── .graphify/              # The code graph and its report
```

## ✅ Testing

The tests live in [`tests/packs/python/python/`](../../../../tests/packs/python/python), mirroring this folder:

- `test_description.py` checks the description and its toolchains.
- `test_skeleton.py` checks the files listed for each toolchain, and the package name.
- `test_commands.py` checks the ten command lines and the refusal of an undeclared toolchain.
- `test_generated_project.py` generates a project from the templates and runs its commands in it.
- `test_other_operations.py` checks that the operations of later phases answer nothing yet.

The `poetry` cases of `test_generated_project.py` skip when Poetry is not installed locally. CI installs Poetry, so
they run there.

```bash
uv run pytest tests/packs/python/python -n 2
```

## 📖 Related documentation

- [t02-language-packs](../../../../docs/specs/03-technical/t02-language-packs/README.md): the specification of the packs.
- [The question catalogue](../../../../docs/specs/02-functional/f11-requirements-interview/question-catalogue.md), which the
  fragment extends, and [E-F11-02](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md).
- [The repository layout](../../../../docs/specs/03-technical/repository-layout.md): where the packs sit.
- [The language pack interface](../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
  and the base class `LanguagePack` in [`../language_pack.py`](../language_pack.py).
- [The packs folder](../README.md), which holds this pack and the TypeScript pack.

<p align="center">
  <sub>Harness-Scaffold, Python language pack · Apache-2.0</sub>
</p>
