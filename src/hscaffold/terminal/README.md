<p align="center">
  <h1 align="center">🖥️ <code>terminal/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The terminal kit</b> of <code>hscaffold</code> is the code that writes to the terminal. It is built on <b>rich</b>,
  and keeps the output of a command <b>plain</b> when no person is watching.
</p>

> [!NOTE]
> **Status:** T0.05 adds `version_flag.py`, with `VersionFlag`, which writes the version for `hscaffold --version`. The
> rest of the kit comes with T0.09: the theme, the colours and icons, the prompts, the progress, and the plain and
> non-interactive output ([t09-terminal-experience](../../../docs/specs/03-technical/t09-terminal-experience/README.md)).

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

This folder holds what `hscaffold` writes to the terminal, apart from the commands' own help. Its users are the people
who run the command line and the scripts that parse its output. It sits in the `hscaffold` package of the
[repository layout](../../../docs/specs/03-technical/repository-layout.md), next to [`commands/`](../commands/README.md),
which calls it.

| Delivers | Specification |
| --- | --- |
| The version line of `hscaffold --version` | [I-T01-01](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md) |
| The rich kit: theme, prompts, progress, plain and non-interactive output | [t09-terminal-experience](../../../docs/specs/03-technical/t09-terminal-experience/README.md) |

## 💼 Business logic

- **Scripts get clean output.** The version line goes to standard output and nothing else, so a script can read it
  ([I-T01-01](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)).
- **Plain output for machines and CI.** The rest of the kit, which comes with T0.09, keeps the output plain when no
  person is watching ([t09-terminal-experience](../../../docs/specs/03-technical/t09-terminal-experience/README.md)).
- **Typer and rich for the terminal** ([D2](../../../docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    root[Root callback of commands/] -->|version flag| flag[VersionFlag.show]
    flag -->|given| out[stdout: name version]
    out --> stop[ctx.exit]
    flag -->|not given| debug[Debug log]
```

1. **The flag.** [`commands/hscaffold_command.py`](../commands/hscaffold_command.py) hands the value of `--version` to
   `VersionFlag.show`.
2. **The line.** [`version_flag.py`](version_flag.py) writes `hscaffold <version>` to standard output when the flag is
   given, then calls the stop function, which ends the command with exit code `0`.
3. **Nothing given.** When the flag is not given, `VersionFlag.show` only logs a debug line and returns.

## 🕸️ Code graph

![graphify graph of terminal](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. It shows the one class of the folder, `VersionFlag`; the
[graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/terminal
```

## 📁 Structure

```text
src/hscaffold/terminal/
├── README.md                 # This page
├── __init__.py               # Makes the folder a package
└── version_flag.py           # VersionFlag: writes the version for hscaffold --version
```

## 🚀 Usage

```bash
uv run hscaffold --version
```

The command prints `hscaffold <version>` and exits.

## ✅ Testing

```bash
uv run pytest tests/terminal -n 2
```

## 📖 Related documentation

- [t09-terminal-experience](../../../docs/specs/03-technical/t09-terminal-experience/README.md), the terminal kit.
- [I-T01-01, the command line](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md).
- [D2, Python with Rich and Typer](../../../docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md).

<p align="center"><sub>Part of <a href="../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
