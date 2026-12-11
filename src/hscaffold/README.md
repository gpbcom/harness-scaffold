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
> [`commands/`](commands/README.md), and the `--version` flag in [`terminal/`](terminal/README.md). T0.08 adds the
> three roots of the exceptions, [`exceptions/`](exceptions/README.md), and the log set-up, the secret mask and the
> error report of [`terminal/`](terminal/README.md). T0.06 adds [`config/`](config/README.md) and
> [`models/config/`](models/config/README.md), the reader and the writer of `harness.yaml`, and T0.07 adds
> [`registry/`](registry/README.md) and [`models/registry/`](models/registry/), the discovery of packs and adapters
> through entry points. T0.09 delivers the terminal kit of [`terminal/`](terminal/README.md): one theme and one icon
> set, the console, the prompts, the summaries and the progress tracker, with the rich or plain output and the
> non-interactive mode. Every other folder holds an empty package, filled by the technical capability named in its row
> below. T1.01 adds [`managed/`](managed/README.md), the renderer of the templates and the text files, with its models in
> [`models/managed/`](models/managed/README.md).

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
    script[hscaffold console script] --> commands[commands/ HscaffoldCommand]
    commands -.->|later tickets| managed[managed/ TemplateRenderer, TextFile]
    commands -->|version flag| terminal[terminal/ VersionFlag]
    commands -->|log set-up and error guard| errors[terminal/ LogSetup, ErrorReport]
    errors -->|raises and maps| exceptions[exceptions/ SEException roots]
    commands --> version[commands/ PackageVersion]
    commands --> config[config/ HarnessConfigFile]
    config -->|validates against| models[models/config/ HarnessConfig]
    config -->|raises| exceptions
    commands -.->|later tickets| modules[modules/]
    modules -.-> packs[packs/]
    modules -.-> adapters[adapters/]
```

1. **The console script.** `pyproject.toml` points `hscaffold` at `HscaffoldCommand.main` in
   [`commands/hscaffold.py`](commands/hscaffold.py), so nothing needs a module-level entry.
2. **The command.** [`commands/`](commands/README.md) builds the Typer application and its root callback, which hands
   `--version` to [`terminal/`](terminal/README.md). The command's `main` also sets up the logs and runs the application
   under the error guard of [`terminal/`](terminal/README.md), which turns an `SEException` into its exit code.
3. **The version.** [`terminal/package_version.py`](terminal/package_version.py) reads the installed metadata of the
   distribution.
4. **The errors.** [`exceptions/`](exceptions/README.md) holds the three roots, `SEException`, `SEError` (exit code `1`)
   and `SEInvalidModelException` (exit code `2`). The families of errors come with the tickets that raise them.
5. **The configuration.** [`config/`](config/README.md) reads `harness.yaml` with `HarnessConfigFile`, validates it
   through the root model `HarnessConfig` of [`models/config/`](models/config/README.md), and writes it back with
   the same class, which refuses a credential before anything is written. Its refusals derive from `SEError`.
6. **The registry.** [`registry/`](registry/README.md) scans the entry points of the groups `hscaffold.language_packs`,
   `hscaffold.git_hosts`, `hscaffold.pm_tools` and `hscaffold.ai_tools` with `EntryPointScanner`, checks that a class
   speaks the interface its kind requires with `ContractVerifier`, and hands the class to the command that asked for it
   through `Registry`. Its models are in [`models/registry/`](models/registry/).
7. **The managed files.** [`managed/`](managed/README.md) fills a template with the validated `harness.yaml`:
   `TemplateRenderer` finds the template by its id, renders every placeholder and writes the result, and `TextFile` is
   the only code that reads and writes text, as UTF-8 with LF line ends and no byte order mark. The refusals derive from
   `SEError` (`SETemplateError` and `SETextFileError`), and the models `Template` and `RenderedFile` are in
   [`models/managed/`](models/managed/README.md). The manifest and the overrides come with later tickets.
8. **The orchestrator.** [`orchestrator/`](orchestrator/README.md) holds the task graph of a ticket's plan.
   [`TaskGraph`](orchestrator/graphs/graph.py) validates the plan's `PlanTask`s, of [`models/plans/`](models/plans/),
   against the project's agent roles and splits them into waves. [`FixedCommand`](orchestrator/fixed_commands/fixed_command.py),
   built by [`FixedCommandFactory`](orchestrator/fixed_commands/factories/fixed_command_factory.py), runs an argument list
   with no shell and keeps a `FixedCommandResult`, of [`models/fixed_commands/`](models/fixed_commands/). The refusals
   derive from `SEGraphError` and `SEFixedCommandError`, in [`orchestrator/exceptions/`](orchestrator/exceptions/).
9. **The folders still empty.** `credentials/`, `modules/`, `packs/` and `adapters/` hold only their package files. The
   dashed arrows above show where later tickets connect them, and are not built yet.

## 🕸️ Code graph

![graphify graph of hscaffold](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of the package, its tests left
out, and is redrawn with the package's folders at each ticket's integration (TKT-29). Its most connected nodes are
listed in the [graph report](.graphify/GRAPH_REPORT.md), which lists its communities. Its hubs are `RegistryEntry`,
`ExitCode`, `HarnessConfig`, `SEInvalidHarnessConfigException` and `SecretMask`. `ExitCode` and the exception roots are
the hubs of [`exceptions/`](exceptions/README.md), `HarnessConfig` is the root model of
[`models/config/`](models/config/README.md), read and written by [`config/`](config/README.md), and `SecretMask` is the
hub of [`terminal/`](terminal/README.md). The graphs of the folders are in their own READMEs: [`commands/`](commands/README.md),
[`config/`](config/README.md), [`exceptions/`](exceptions/README.md), [`managed/`](managed/README.md) and [`terminal/`](terminal/README.md).

## 📁 Structure

```text
src/hscaffold/
├── __init__.py               # Makes the package importable
├── commands/                 # One Typer command class per command: HscaffoldCommand, PackageVersion (T0.05)
├── exceptions/               # The three roots of the errors and their exit codes (T0.08)
├── terminal/                 # Version flag, log set-up, secret mask, error report (T0.05, T0.08); theme, console, prompts, summaries, progress (T0.09)
├── models/                   # The Pydantic models by domain and entity, with their enums and exceptions (D37)
├── config/                   # Reading, validating and writing harness.yaml (technical capability T1)
├── registry/                 # Discovery of packs and adapters through entry points (T1)
├── runnables/                # Runnable, AsyncRunnable and the generic RunnableFactory, as SimpleERP's (D36)
├── managed/                  # Template rendering and text files (T1.01); manifest, overrides and drift later (T7)
├── credentials/              # Keyring and environment variables (T8)
├── orchestrator/             # Task graph, agent runs, worktrees, hand-offs and progress (T6)
├── modules/                  # The features: setup, adoption, lifecycle, specs, tickets, board, rules, qa (F1 to F8)
├── packs/                    # Language packs: python and typescript (T2)
└── adapters/                 # git, pm and ai adapters, each with its templates (T3, T4, T5)
```

## 🚀 Usage

After `uv sync`, from the repository root:

```bash
uv run hscaffold --version
uv run hscaffold --help
```

## ✅ Testing

```bash
uv run pytest tests/commands tests/terminal -n 2
```

The tests of the package mirror its folders under [`tests/`](../../tests).

## 📖 Related documentation

- [Repository layout](../../docs/specs/03-technical/repository-layout.md), which gives the tree of the package.
- [t01-engine-core](../../docs/specs/03-technical/t01-engine-core/README.md), the engine's technical capability.
- [t09-terminal-experience](../../docs/specs/03-technical/t09-terminal-experience/README.md), the terminal kit.
- [D2, Python with Rich and Typer](../../docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md) and
  [D16, the names Harness-Scaffold and hscaffold](../../docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md).

<p align="center"><sub>Part of <a href="../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
