<p align="center">
  <h1 align="center">🖥️ <code>terminal/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The terminal kit</b> of <code>hscaffold</code> is the code that writes to the terminal. Its logs and its errors go to
  <b>standard error</b>, and keep <b>standard output</b> stable for scripts, with no <b>secret</b> in either.
</p>

> [!NOTE]
> **Status:** T0.05 adds `version_flag.py`, with `VersionFlag`, which writes the version for `hscaffold --version`.
> T0.08 adds the logging and error modules: `secret_mask.py` (`SecretMask`), `log_setup.py` (`LogSetup`) and
> `error_report.py` (`ErrorReport`). T0.09 brings the rest of the kit: the rich theme, the colours and icons, the
> prompts, the progress, and the plain and non-interactive output
> ([t09-terminal-experience](../../../docs/specs/03-technical/t09-terminal-experience/README.md)).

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

This folder holds what `hscaffold` writes to the terminal, apart from the commands' own help, and the logging that
goes with it. Its users are the people who run the command line and the scripts that parse its output. It sits in the
`hscaffold` package of the [repository layout](../../../docs/specs/03-technical/repository-layout.md), next to
[`commands/`](../commands/README.md), which calls it.

| Delivers | Specification |
| --- | --- |
| The version line of `hscaffold --version` | [I-T01-01](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md) |
| Logs on stderr, a stable stdout for scripts | [REQ-T01-04](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md) |
| Errors that say what to do | [REQ-T09-06](../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md) |
| No credential in a log or an error | [REQ-T08-03](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), [NFR-SEC-02](../../../docs/specs/05-non-functional/security.md#measure) |
| The rich kit: theme, prompts, progress, plain and non-interactive output | [t09-terminal-experience](../../../docs/specs/03-technical/t09-terminal-experience/README.md) (T0.09) |

## 💼 Business logic

- **Scripts get clean output.** The version line goes to standard output and nothing else, so a script can read it
  ([I-T01-01](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)).
- **Standard output is the same at every log level.** The level chosen with `HSCAFFOLD_LOG_LEVEL` changes only what is
  logged, on standard error, never what a command prints on standard output
  ([REQ-T01-04](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)).
- **An unknown level is not fatal.** A value that names no level keeps `WARNING`, and the warning names the levels
  accepted, without quoting the value typed.
- **Errors say what to do.** An engine error is written as its cause, then its action, and the process ends with the
  exit code of the error ([REQ-T09-06](../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)).
- **No secret in a log or an error.** A registered secret is replaced by `***` in every log line, in every exception
  text and in every error written on stderr. Logs keep only the number of characters of a secret, and the type name of
  an error, never its text
  ([REQ-T08-03](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md),
  [NFR-SEC-02](../../../docs/specs/05-non-functional/security.md#measure)).
- **Plain output for machines and CI.** The rest of the kit, which comes with T0.09, keeps the output plain when no
  person is watching ([t09-terminal-experience](../../../docs/specs/03-technical/t09-terminal-experience/README.md)).
- **Typer and rich for the terminal** ([D2](../../../docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    entry["Entry of the command line: HscaffoldCommand.main"] -->|configure| setup[LogSetup.configure]
    setup -->|level from HSCAFFOLD_LOG_LEVEL| handler[One stderr handler on hscaffold]
    handler -->|every record| mask[SecretMask.filter]
    entry -->|guard the application| guard[ErrorReport.guard]
    guard -->|SE exception| report[ErrorReport.write]
    report -->|cause and action, masked| err[stderr]
    report -->|exit code| stop[Process ends]
    flag[Root callback] -->|version flag| out[VersionFlag.show: stdout]
```

1. **The level.** `LogSetup` reads `HSCAFFOLD_LOG_LEVEL` ([`log_setup.py`](log_setup.py)). It accepts `CRITICAL`,
   `DEBUG`, `ERROR`, `INFO` and `WARNING`, in any case. An unset, empty or unknown value gives `WARNING`, and an
   unknown one also logs a warning.
2. **The handler.** `LogSetup.configure` puts one stderr handler on the `hscaffold` logger, replacing any handler it
   added before, and attaches the mask to it. Logs of other loggers are not touched.
3. **The mask.** [`secret_mask.py`](secret_mask.py) holds the registered secrets. `SecretMask.filter` masks the message,
   the exception text and the stack of each record, the longest secret first, and replaces each with `***`.
4. **The error.** `ErrorReport.guard` ([`error_report.py`](error_report.py)) runs the Typer application with the
   program name. When it raises an `SEException`, `ErrorReport.write` writes its cause and its action on stderr, masked,
   and returns its exit code.
5. **The version.** [`version_flag.py`](version_flag.py) writes `hscaffold <version>` to standard output when the flag is
   given, then calls the stop function, which ends the command with exit code `0`. When the flag is not given,
   `VersionFlag.show` only logs a debug line and returns.

> [!NOTE]
> `HscaffoldCommand.main` in [`commands/`](../commands/hscaffold_command.py) builds the `SecretMask`, configures
> `LogSetup` with it, and runs the Typer application through `ErrorReport.guard`, so the command line uses all three.

## 🕸️ Code graph

![graphify graph of terminal](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. It shows the four classes of the folder, `VersionFlag`,
`SecretMask`, `LogSetup` and `ErrorReport`; the [graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/terminal
```

## 📁 Structure

```text
src/hscaffold/terminal/
├── README.md                 # This page
├── __init__.py               # Makes the folder a package
├── error_report.py           # ErrorReport: writes an SE exception on stderr and returns its exit code
├── log_setup.py              # LogSetup: one stderr handler on the hscaffold logger, at HSCAFFOLD_LOG_LEVEL
├── secret_mask.py            # SecretMask: log filter that masks registered secrets as ***
└── version_flag.py           # VersionFlag: writes the version for hscaffold --version
```

## 🚀 Usage

```bash
uv run hscaffold --version
HSCAFFOLD_LOG_LEVEL=DEBUG uv run hscaffold --version
```

The first command prints `hscaffold <version>` on standard output and exits. The second prints the same line, and its
debug logs on standard error, so `2>/dev/null` gives a script the same output at any level.

## ✅ Testing

```bash
uv run pytest tests/terminal -n 2
```

## 📖 Related documentation

- [t09-terminal-experience](../../../docs/specs/03-technical/t09-terminal-experience/README.md), the terminal kit.
- [REQ-T01-04, logs on stderr and a stable stdout](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md).
- [REQ-T09-06, errors that say what to do](../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md).
- [REQ-T08-03, no credential in a configuration file or a log](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md).
- [I-T01-01, the command line](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md).
- [NFR-SEC-02, security measures](../../../docs/specs/05-non-functional/security.md#measure).
- [D2, Python with Rich and Typer](../../../docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md).

<p align="center"><sub>Part of <a href="../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
