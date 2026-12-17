<p align="center">
  <h1 align="center">⚙️ <code>hscaffold/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Typer" src="https://img.shields.io/badge/cli-Typer-009688">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The <code>hscaffold</code> package</b> is the <b>engine</b> of Harness-Scaffold, with its first-party language
  packs and adapters, in <b>one installable package</b>. Its packs and adapters register through the same entry points
  a third-party package uses.
</p>

> [!NOTE]
> **Status:** T0.05 builds the package's one command, `hscaffold --version` and `hscaffold --help`, in
> [`command/`](command/README.md), and the `--version` flag in [`terminal/`](core/terminal/README.md). T0.08 adds the
> three roots of the exceptions, [`exception/`](core/exception/README.md), and the log set-up, the secret mask and the
> error report of [`terminal/`](core/terminal/README.md). T0.06 adds [`config/`](core/config/README.md) and
> [`model/core/config/README.md`](model/core/config/README.md), the reader and the writer of `harness.yaml`, and T0.07 adds
> [`registry/`](extension/registry/README.md) and [`model/registry/`](model/extension/registry/), the discovery of packs and adapters
> through entry points. T0.09 delivers the terminal kit of [`terminal/`](core/terminal/README.md): one theme and one icon
> set, the console, the prompts, the summaries and the progress tracker, with the rich or plain output and the
> non-interactive mode. Every other folder holds an empty package, filled by the technical capability named in its row
> below. T1.01 adds [`managed/`](engine/managed/README.md), the renderer of the templates and the text files, with its models in
> [`model/engine/managed/README.md`](model/engine/managed/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`hscaffold` is the Python package that the `hscaffold` command runs. It holds the engine, the packs that know a
language, and the adapters that talk to a git host, a project manager or an AI tool. It is laid out as in the
[repository layout](../../docs/specs/03-technical/repository-layout.md), one package under `src/hscaffold/`, and it
is the only package of the repository's `src/`.

It is built by [`pyproject.toml`](../../pyproject.toml), which declares the console script, and tested from
[`tests/`](../../tests), which mirrors the package folder by folder.

| Delivers | Specification |
| --- | --- |
| One installable package with one console script | [REQ-T01-01](../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md) |
| Packs and adapters that register through entry points, as third-party ones do | [REQ-T01-05](../../docs/specs/03-technical/t01-engine-core/README.md) |

## 💼 Business logic

- **One package to install and to update.** A company runs one `hscaffold` command on every machine and in CI, with
  no second package to keep in step ([REQ-T01-01](../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md)).
- **Packs and adapters are replaceable.** A first-party pack or adapter uses the same plugin interface as a third-party
  one, so a company can add its own without changing the engine
  ([repository layout](../../docs/specs/03-technical/repository-layout.md)).
- **The command line is one contract.** Standard output and exit codes are what scripts rely on
  ([I-T01-01](../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    script[hscaffold console script] --> command[command/ HscaffoldCommand]
    command -.->|later tickets| managed[managed/ TemplateRenderer, TextFile]
    command -->|version flag| terminal[terminal/ VersionFlag]
    command -->|log set-up and error guard| errors[terminal/ LogSetup, ErrorReport]
    errors -->|raises and maps| exception[exception/ SEException roots]
    command --> version[command/ PackageVersion]
    command --> config[config/ HarnessConfigFile]
    config -->|validates against| model[model/config/ HarnessConfig]
    config -->|raises| exception
    command -.->|later tickets| module[module/]
    module -.-> pack[pack/]
    module -.-> adapter[adapter/]
```

1. **The console script.** `pyproject.toml` points `hscaffold` at `HscaffoldCommand.main` in
   [`command/hscaffold.py`](command/hscaffold.py), so nothing needs a module-level entry.
2. **The command.** [`command/`](command/README.md) builds the Typer application and its root callback, which hands
   `--version` to [`terminal/`](core/terminal/README.md). The command's `main` also sets up the logs and runs the application
   under the error guard of [`terminal/`](core/terminal/README.md), which turns an `SEException` into its exit code.
3. **The version.** [`core/terminal/version/version.py`](core/terminal/version/version.py) reads the installed metadata of the
   distribution.
4. **The errors.** [`exception/`](core/exception/README.md) holds the three roots, `SEException`, `SEError` (exit code `1`)
   and `SEInvalidModelException` (exit code `2`). The families of errors come with the tickets that raise them.
5. **The configuration.** [`config/`](core/config/README.md) reads `harness.yaml` with `HarnessConfigFile`, validates it
   through the root model `HarnessConfig` of [`model/core/config/README.md`](model/core/config/README.md), and writes it back with
   the same class, which refuses a credential before anything is written. Its refusals derive from `SEError`.
6. **The registry.** [`registry/`](extension/registry/README.md) scans the entry points of the groups `hscaffold.language_packs`,
   `hscaffold.git_hosts`, `hscaffold.pm_tools` and `hscaffold.ai_tools` with `EntryPointScanner`, checks that a class
   speaks the interface its kind requires with `ContractVerifier`, and hands the class to the command that asked for it
   through `Registry`. Its models are in [`model/registry/`](model/extension/registry/).
7. **The managed files.** [`managed/`](engine/managed/README.md) fills a template with the validated `harness.yaml`:
   `TemplateRenderer` finds the template by its id, renders every placeholder and writes the result, and `TextFile` is
   the only code that reads and writes text, as UTF-8 with LF line ends and no byte order mark. The refusals derive from
   `SEError` (`SETemplateError` and `SETextFileError`), and the models `Template` and `RenderedFile` are in
   [`model/engine/managed/README.md`](model/engine/managed/README.md). The manifest and the overrides come with later tickets.
8. **The orchestrator.** [`orchestrator/`](engine/orchestrator/README.md) holds the task graph of a ticket's plan.
   [`TaskGraph`](engine/orchestrator/run/graph/graph.py) validates the plan's `PlanTask`s, of [`model/plan/`](model/engine/orchestrator/run/graph/),
   against the project's agent roles and splits them into waves. [`FixedCommand`](engine/orchestrator/run/command/command.py),
   built by [`FixedCommandFactory`](engine/orchestrator/run/command/factory/factory.py), runs an argument list
   with no shell and keeps a `FixedCommandResult`, of [`model/fixed/command/`](model/engine/orchestrator/run/command/). The refusals
   derive from `SEGraphError` and `SEFixedCommandError`, in [`orchestrator/exception/`](engine/orchestrator/run/command/exception/).
9. **The folders still empty.** `credential/`, `module/`, `pack/` and `adapter/` hold only their package files. The
   dashed arrows above show where later tickets connect them, and are not built yet.

## 🕸️ Code graph

![graphify graph of hscaffold](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of the package, its tests left
out, and is redrawn with the package's folders at each ticket's integration (TKT-29). Its most connected nodes are
listed in the [graph report](.graphify/GRAPH_REPORT.md), which lists its communities. Its hubs are `RegistryEntry`,
`ExitCode`, `HarnessConfig`, `SEInvalidHarnessConfigException` and `SecretMask`. `ExitCode` and the exception roots are
the hubs of [`exception/`](core/exception/README.md), `HarnessConfig` is the root model of
[`model/core/config/README.md`](model/core/config/README.md), read and written by [`config/`](core/config/README.md), and `SecretMask` is the
hub of [`terminal/`](core/terminal/README.md). The graphs of the folders are in their own READMEs: [`command/`](command/README.md),
[`config/`](core/config/README.md), [`exception/`](core/exception/README.md), [`managed/`](engine/managed/README.md) and [`terminal/`](core/terminal/README.md).

## 📁 Structure

```text
src/hscaffold/
├── __init__.py        # Makes the package importable
├── command/           # The command line: one Typer command class per command, with no logic
├── core/              # The foundations, which use nothing of the engine but the models (D54)
│   ├── config/        # Reading, validating and writing harness.yaml (T1)
│   ├── credential/    # Keyring and environment variables (T8)
│   ├── exception/     # The three roots of the errors and their exit codes
│   ├── file/          # Text files written atomically, and locks between processes
│   ├── git/           # The Git calls, one AsyncRunnable each
│   ├── runnable/      # Runnable, AsyncRunnable and the generic RunnableFactory, as SimpleERP's (D36)
│   └── terminal/      # Output, prompts, progress, logs, errors and the version (T9)
├── engine/            # What runs and writes
│   ├── managed/       # Templates, rendering, manifest, overrides and drift (T7)
│   └── orchestrator/  # Agent runs, task graph, worktrees, hand-offs, limits and progress (T6)
├── extension/         # What can be plugged in
│   ├── adapter/       # The git, pm and ai adapters, each with its templates (T3, T4, T5)
│   ├── catalog/       # The providers, their models and their tiers
│   ├── pack/          # The language packs: python and typescript (T2)
│   └── registry/      # Discovery of packs and adapters through entry points (T1)
├── model/             # The Pydantic models, in the same folders as the code that uses them (D37)
└── module/            # The features: setup, adoption, lifecycle, spec, ticket, board, rule, qa (F1 to F8)
```

## 🚀 Usage

After `uv sync`, from the repository root:

```bash
uv run hscaffold --version
uv run hscaffold --help
```

## ✅ Testing

```bash
uv run pytest tests/command tests/core/terminal -n 2
```

The tests of the package mirror its folders under [`tests/`](../../tests).

## 📖 Related documentation

- [Repository layout](../../docs/specs/03-technical/repository-layout.md), which gives the tree of the package.
- [t01-engine-core](../../docs/specs/03-technical/t01-engine-core/README.md), the engine's technical capability.
- [t09-terminal-experience](../../docs/specs/03-technical/t09-terminal-experience/README.md), the terminal kit.
- [D2, Python with Rich and Typer](../../docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md) and
  [D16, the names Harness-Scaffold and hscaffold](../../docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md).

<p align="center"><sub>Part of <a href="../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
