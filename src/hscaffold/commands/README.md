<p align="center">
  <h1 align="center">🧰 <code>commands/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Typer" src="https://img.shields.io/badge/cli-Typer-009688">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The command line of <code>hscaffold</code></b> is a <b>Typer</b> application built by one class per command. Each
  class holds <b>no logic</b>: it parses the arguments and calls a module, so that the output and the exit codes stay
  the contract of the command line.
</p>

> [!NOTE]
> **Status:** T0.05 builds the root command, `hscaffold --version` and `hscaffold --help`, with no sub-command yet. The
> sub-commands `init`, `adopt`, `upgrade`, `doctor`, `uninstall`, `spec`, `rule`, `ticket`, `board`, `release`, `qa`
> and `hook` come in later phases of the roadmap, with the rest of [I-T01-01](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md).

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

This folder holds the command classes of `hscaffold`, the one command line of Harness-Scaffold. A person or a CI job
runs it from a terminal; the engine's modules do the work behind it. The folder sits in the `hscaffold` package of the
[repository layout](../../../docs/specs/03-technical/repository-layout.md), and the package is described in its
[README](../README.md).

It imports the terminal kit's [`VersionFlag`](../terminal/version_flag.py), [`ErrorReport`](../terminal/error_report.py),
[`LogSetup`](../terminal/log_setup.py) and [`SecretMask`](../terminal/secret_mask.py), and its own
[`PackageVersion`](package_version.py). Nothing imports it except the console script declared in
[`pyproject.toml`](../../../pyproject.toml).

| Delivers | Specification |
| --- | --- |
| One installable package with one console script, and one command class per command | [REQ-T01-01](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md) |
| The command line: stdout and exit codes are the contract | [I-T01-01](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md) |
| Logs on stderr, a stable stdout for scripts | [REQ-T01-04](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md) |
| Errors that say what to do, with their exit code | [REQ-T09-06](../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md) |
| Every command can run again and does nothing twice | [REQ-T01-03](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md) |

## 💼 Business logic

- **One command, one entry point.** A company installs one package and gets one `hscaffold` command, so the harness is
  the same on every machine and in CI ([REQ-T01-01](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md)).
- **A command class holds no logic.** The rules live in the modules. A command only reads its arguments and calls a
  module, so the same rule gives the same answer whether a person or an agent runs it
  ([REQ-T01-01](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md)).
- **Scripts can rely on the output.** Standard output and the exit codes are the contract, so a CI step or a hook can
  parse them ([I-T01-01](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)).
  Standard output is the same at every log level: `HSCAFFOLD_LOG_LEVEL` only changes what goes to stderr
  ([REQ-T01-04](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)).
- **Errors say what to do.** A failed run prints its message on stderr, with the exit code `1` for a failed run or
  check and `2` for a usage or configuration error, and no secret is printed
  ([REQ-T09-06](../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)).
- **Running a command twice changes nothing the second time.** Every command has a second-run test in
  [`tests/commands/`](../../../tests/commands/test_second_run.py)
  ([REQ-T01-03](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- **Typer for the command line** ([D2](../../../docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md)), and
  the name `hscaffold` ([D16](../../../docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    shell[Terminal] --> script[hscaffold console script]
    script --> main[HscaffoldCommand.main]
    main --> mask[SecretMask]
    main --> logs[LogSetup.configure, stderr]
    main --> guard[ErrorReport.guard]
    guard --> app[HscaffoldCommand.application]
    app --> callback[Root callback]
    callback -->|--version| flag[VersionFlag.show]
    flag --> reader[PackageVersion.read]
    reader --> meta[(Installed metadata)]
    flag --> out[stdout, exit 0]
    guard -->|SE exception| report[stderr message, exit 1 or 2]
    main --> exit[sys.exit with the code]
```

1. **The console script.** `pyproject.toml` declares `hscaffold` as
   `hscaffold.commands.hscaffold_command:HscaffoldCommand.main`, a static method, because nothing sits at module level
   and no method is a class method ([D37](../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md), [`pyproject.toml`](../../../pyproject.toml)).
2. **The static method.** `HscaffoldCommand.main` builds one `HscaffoldCommand` and one `SecretMask`, configures logging with `LogSetup`, which
   sends logs to stderr at `HSCAFFOLD_LOG_LEVEL` (`WARNING` by default), then runs the Typer application through
   `ErrorReport.guard` and exits with its code, in [`hscaffold_command.py`](hscaffold_command.py). The class holds no
   logic of its own: it only calls these modules.
3. **The application.** `HscaffoldCommand.application()` builds the Typer application, with no sub-command yet, and
   registers its root callback, `_root`, in [`hscaffold_command.py`](hscaffold_command.py). With no argument, Typer
   prints the help, in plain text when `ModeProbe.help_markup()` finds plain mode (no terminal, `NO_COLOR`,
   `TERM=dumb`).
4. **The guard.** `ErrorReport.guard` runs the application and returns `0` when it returns. An `SE` exception is
   written to stderr by `ErrorReport.write`, which returns its exit code: `1` for a failed run or check, `2` for a
   usage or configuration error ([`error_report.py`](../terminal/error_report.py)).
4. **The root callback.** `_root` declares the `--version` option, eager so that it is handled first, and hands its
   value to `VersionFlag.show`, in [`hscaffold_command.py`](hscaffold_command.py).
5. **The flag.** When `--version` is given, `VersionFlag.show` writes `hscaffold <version>` to standard output and ends
   the command, in [`version_flag.py`](../terminal/version_flag.py).
6. **The version.** `PackageVersion.read` returns the version of the installed `harness-scaffold` distribution from
   its metadata, in [`package_version.py`](package_version.py).

## 🕸️ Code graph

![graphify graph of commands](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `HscaffoldCommand`, with
seven edges, and `PackageVersion`, with six; the [graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/commands
```

## 📁 Structure

```text
src/hscaffold/commands/
├── README.md                 # This page
├── __init__.py               # Makes the folder a package
├── hscaffold_command.py      # HscaffoldCommand: the Typer application, its root callback and the console-script entry
├── package_version.py        # PackageVersion: reads the installed version from the package metadata
└── .graphify/                # The code graph of this folder, drawn by readmes.py
```

## 🚀 Usage

After `uv sync`, from the repository root:

```bash
uv run hscaffold --version
uv run hscaffold --help
HSCAFFOLD_LOG_LEVEL=DEBUG uv run hscaffold --version
```

`--version` prints `hscaffold <version>` and exits with code `0`. `--help` prints the help of the command line. With
`HSCAFFOLD_LOG_LEVEL=DEBUG`, the logs of the run appear on stderr, and the line on stdout is the same as without it.

## ✅ Testing

```bash
uv run pytest tests/commands -n 2
```

The tests in [`tests/commands/`](../../../tests/commands) run the console script as a child process, check the root
command and the version reader, and run `--version` and `--help` twice to check that the second run changes nothing.

## 📖 Related documentation

- [t01-engine-core](../../../docs/specs/03-technical/t01-engine-core/README.md), the technical capability of the engine,
  with [REQ-T01-01](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md),
  [REQ-T01-03](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md) and
  [I-T01-01](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md),
  [REQ-T01-04](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md).
- [t09-terminal-experience](../../../docs/specs/03-technical/t09-terminal-experience/README.md), with
  [REQ-T09-06](../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md).
- [D2, Python with Rich and Typer](../../../docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md) and
  [D16, the names Harness-Scaffold and hscaffold](../../../docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md).
- [Repository layout](../../../docs/specs/03-technical/repository-layout.md).

<p align="center"><sub>Part of <a href="../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
