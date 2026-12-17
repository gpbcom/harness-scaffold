<p align="center">
  <h1 align="center">📏 <code>conventions/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence AGPL-3.0" src="https://img.shields.io/badge/licence-AGPL--3.0-663399">
</p>

<p align="center">
  The <b>convention tests</b> of Harness-Scaffold's <code>AGENT.md</code>: one scanner per rule, run against every Python
  file of <code>src/hscaffold/</code> and <code>tests/</code>, so that the code keeps its shape without a reviewer
  checking it by hand. Each rule is proved by a <b>broken fixture</b> that it must refuse.
</p>

> [!NOTE]
> **Status:** the scanners and fixtures of the rules of `AGENT.md` exist, built by the bootstrap harness (`T0.04`) and
> the tickets of phase `T3`. The engine's own rules, such as the command and layout ones, are enforced as the engine
> grows (`T3.01` onwards).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

These tests are the executable half of [`AGENT.md`](../../AGENT.md): the rules of the file are written for people, and
each one that a test can judge is checked here, on every Python file of the repository, in CI (`pytest tests/convention
-n 2`). The rules a test cannot judge are kept by review (LV-P0-01).

The folder sits under `tests/`, next to the other repository-level tests, and holds no code of the engine itself. Its
rules follow the repository layout of [`repository-layout.md`](../../docs/specs/03-technical/repository-layout.md),
so that a new package is covered without any change here.

| Delivers | Specification |
| --- | --- |
| Convention tests, one per rule of `AGENT.md` | [REQ-T01-06](../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md) |
| The engine's code follows the rules of its own `AGENT.md` | [D21](../../docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md) |
| The layout the rules read | [Repository layout](../../docs/specs/03-technical/repository-layout.md) |

## 💼 Business logic

A convention is a rule a reviewer would otherwise have to repeat on every change. Keeping them in tests means that a
breach is found the same way every time, before a merge, and that the engine stays readable as it grows.

| Rule kind | Why it matters |
| --- | --- |
| File shape (one class per file, five files per folder, no folder name as a file prefix) | A reader finds each entity where its name says it is |
| Names (kebab-case data, units in names, `SE` exceptions) | Files and keys read the same to people and to the engine |
| Typing and docstrings | The engine's public surface is typed and documented (D577) |
| Logging and messages | Every failure is traceable before it is raised |
| Harness-Scaffold rules (Typer only in `command/`, layer imports) | The engine keeps its layers (D54), and its command line stays in one place |

### No folder name as a file prefix

A Python file's name never starts with the name of a folder it sits in, as a prefix: `modules/lifecycle/doctors/diagnostic.py`,
never `doctor_diagnostic.py`. Every folder between `src/hscaffold/` (or `tests/`) and the file counts, under its own name
and its **singular**, so `request_budgets/` bans `request_budgets_` and `request_budget_`. A name ending in `xes` loses
only `es`, so `indexes/` bans `index_`. The clean fixture
[`fixtures/clean/src/hscaffold/module/rule/index/`](fixtures/clean/src/hscaffold/module/rule/index/) shows it.
The scanner [`entity_folder.py`](scanner/shape/entity_folder.py) holds that rule, which reverses D580.

### Each layer uses only the ones below it

The engine is in layers (D54): `command` → `module` → `engine` → `extension` → `core` → `model`. A file imports its own
layer and the ones below it, never one above, and no Python file sits beside them. `model/` uses nothing of `core/` but
the root exceptions, and never logs (D37). Without the test, one import added in a hurry would turn the layers back into
folders side by side. The scanner is [`layer_import.py`](scanner/layout/layer_import.py), and
[`test_layer_import.py`](scanner/layout/test_layer_import.py) tries every pair of layers in both directions.

## ⚙️ How it works

```mermaid
flowchart LR
    pytest[pytest] --> test[Test class per rule]
    test --> scanner[Scanner of the rule]
    scanner --> tree[src/hscaffold and tests]
    scanner --> breaches[path:line breaches]
    test --> fixture[Broken fixture]
    fixture --> scanner
```

1. **Each rule is one scanner.** A scanner reads the Python files of the repository and returns its breaches as
   `path:line` texts. The shared base is [`base/rule.py`](base/rule.py), and each rule lives in `scanner/<topic>/`.
2. **The file-name rule** reads every file below `src/hscaffold/` and `tests/`. [`entity_folder.py`](scanner/shape/entity_folder.py)
   takes each enclosing folder's name and its singular (`_singular`: `ies` becomes `y`, `sses`, `statuses`, `ches` and
   `xes` lose `es`, and a plain `s` goes), then refuses a file whose name, without `test_`, starts with one of them and
   an underscore. Its exempt files are `__init__.py`, `conftest.py`, `helpers.py`, `enums.py`, the grouped exception
   files (`*_exceptions.py`, `*_errors.py`) and the bootstrap harness's tests.
3. **Each fixture proves its rule.** A broken fixture, a `*.py.txt` file under [`fixtures/`](fixtures), is copied into a
   temporary tree as `.py` by [`base/fixture_tree.py`](base/fixture_tree.py), so that no tool reads it as code, and the
   scanner must refuse it exactly once and name the file. The clean fixture, [`fixtures/clean/`](fixtures/clean), follows
   every rule and must pass them all.
4. **The layer rule** reads every import of `src/hscaffold/`, absolute or relative, at the top of a file or inside a
   function, and compares the layer of the file with the layer it names. [`layer_import.py`](scanner/layout/layer_import.py)
   holds the order of the layers in `LAYERS`.
5. **The catalogue** of the rules, in [`catalog/`](catalog), lists each rule with its scanner and its fixture, and
   [`helpers.py`](helpers.py) holds the constants the rules share, such as the folders whose names only look alike.

## 🕸️ Code graph

![graphify graph of tests/convention](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are the base classes of the
scanners (`ConventionRule`, `RuleScanner`) and the log scanners (`LogScanner`, `LoggerArgumentScanner`); the
[graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder tests/convention
```

## 📁 Structure

```text
tests/convention/
├── README.md                       # This page
├── helpers.py                      # The constants the rules share
├── test_agent_md.py                # AGENT.md keeps its table of rules
├── test_broken_fixtures.py         # Every broken fixture is refused, once, by its rule
├── test_new_package.py             # A new package is covered without change
├── test_repository_conventions.py  # The repository itself passes every rule
├── base/                           # The shared scanner base and the fixture loader
├── catalog/                        # The list of rules, with their scanners and fixtures
├── fixtures/                       # One broken fixture per rule, and clean/, which passes them all
└── scanner/                        # One scanner per rule, in a folder per topic
    ├── ...                         # annotations, banners, docstrings, imports, logs, layout...
    ├── name/                       # Names: kebab-case, units
    └── shape/                      # File shape: classes, folders, entities, module level
```

## ✅ Testing

```bash
uv run pytest tests/convention -n 2
```

## 📖 Related documentation

- [REQ-T01-06](../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md),
  the engine's code follows its `AGENT.md`.
- [D21](../../docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md), its own rules are SimpleERP's
  `AGENT.md`.
- [Repository layout](../../docs/specs/03-technical/repository-layout.md), the folders the rules read.
- [`AGENT.md`](../../AGENT.md), the rules themselves, with the table of every convention and its scanner.

<p align="center"><sub>Part of <a href="../../README.md">Harness-Scaffold</a>, the generic engine of SimpleERP's ticket harness · AGPL-3.0</sub></p>
