<p align="center">
  <h1 align="center">🚨 <code>exception/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The exceptions</b> of <code>hscaffold</code> are the three roots every error of the engine derives from. Each one
  says <b>what went wrong</b>, <b>what to do next</b>, and the <b>exit code</b> a command ends with.
</p>

> [!NOTE]
> **Status:** T0.08 adds the three roots, `SEException`, `SEError` and `SEInvalidModelException`, and `ExitCode`. T2.05
> adds the exit code `ExitCode.CANCELLED` (`130`), returned when the person presses Ctrl+C. The
> families of errors and the invalid models come with the tickets that raise them. The rules of every message are in
> [REQ-T09-06](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md).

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

This folder holds every exception of the engine that fits no grouped file: the roots of the hierarchy and the exit codes
they carry. Its users are the people who run the command line, who read its messages and its exit code, and the code of
the packs and adapters that raise them. It sits in the `hscaffold` package of the
[repository layout](../../../../docs/specs/03-technical/repository-layout.md), beside [`terminal/`](../terminal/README.md), whose
`ErrorReport` writes an exception on standard error and returns its exit code.

| Delivers | Specification |
| --- | --- |
| The messages that say what went wrong and what to do | [REQ-T09-06](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md) |
| The exception classes, one root per kind of failure, in the engine's code | [REQ-T01-06](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md) |
| The exit codes of the command line | [I-T01-01](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md) |
| No credential in a message or a log | [REQ-T08-03](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) |

## 💼 Business logic

- **Every error says what to do.** A message has a cause that names the file, key, tool or value involved, and an action
  the person can take next. One sentence sits on each line ([REQ-T09-06](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)).
- **A script can tell a failure from a bad input.** A failed run or check ends with exit code `1`, and an invalid
  configuration or input ends with exit code `2`, so that a pipeline reacts to each differently
  ([I-T01-01](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)).
- **Ctrl+C is a choice, not a failure.** When the person presses Ctrl+C, the command ends with exit code `130`, the
  conventional code of an interrupt, and nothing is written. A script can tell it from a failure. The setup wizard's
  error flow is in [UC-F1-01](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md).
- **No secret in a message.** A message names what went wrong without quoting a credential, and the log keeps the type of
  the error rather than its text when the text might hold one ([REQ-T08-03](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- **One naming rule for the engine's code.** Every exception starts with `SE`, and the engine's code follows the rules of
  SimpleERP's `AGENT.md` ([REQ-T01-06](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)).

## ⚙️ How it works

```mermaid
classDiagram
    direction TB
    class Exception
    class SEException {
        +EXIT_CODE ExitCode
        +cause str
        +action str
        +exit_code ExitCode
        +message str
    }
    class SEError {
        +EXIT_CODE ExitCode
    }
    class SEInvalidModelException {
        +EXIT_CODE ExitCode
    }
    class ExitCode {
        <<enumeration>>
        CANCELLED 130
        FAILURE 1
        SUCCESS 0
        USAGE 2
    }
    Exception <|-- SEException
    SEException <|-- SEError
    SEException <|-- SEInvalidModelException
    SEException ..> ExitCode
```

1. **The roots.** [`base_exceptions.py`](base_exceptions.py) defines `SEException`, the root of every exception of the
   engine. It takes a cause and an action, and its message is the two of them, one sentence per line.
2. **The exit code.** Each root sets its `EXIT_CODE` from [`enums.py`](enums.py): `SEError` ends with `ExitCode.FAILURE`
   (`1`), and `SEInvalidModelException` with `ExitCode.USAGE` (`2`). `SEException` alone defaults to `FAILURE`. The
   interrupt is not an exception: the command line returns `ExitCode.CANCELLED` (`130`) directly when Ctrl+C is pressed.
3. **The message.** `SEException.__init__(cause, action)` strips both sentences. The `message` property, which is also
   `str(error)`, is the cause, a line break and the action. `cause` and `action` stay readable attributes, which is how
   `ErrorReport` writes them one per line, and `exit_code` is the `EXIT_CODE` of the class of the exception.
4. **The exit codes.** `ExitCode` is an `IntEnum`, sorted by name: `CANCELLED` (130, the person pressed Ctrl+C and
   nothing was written), `FAILURE` (1, the work failed or a check found a problem), `SUCCESS` (0) and `USAGE` (2, an
   invalid configuration, option or folder). A subclass may override `EXIT_CODE`: for example `SETerminalNonInteractiveError`
   and `SEHarnessFileKeyInvalid` end with `USAGE` though they derive from `SEError`.
5. **The families.** A family of errors, `SE<Domain>Error`, derives from `SEError`, and an invalid model,
   `SEInvalid<Model>Exception`, from `SEInvalidModelException`. Each one lives in a grouped file, as below.
6. **The export.** [`__init__.py`](__init__.py) re-exports the three roots, so callers import from the package.

### Adding a family

- An error family goes in `exception/<domain>_errors.py`, its base `SE<Domain>Error` first, then its subclasses sorted
  by name.
- An invalid model goes in `exception/<model>_exceptions.py`, its base `SEInvalid<Model>Exception` first.
- Each new class is re-exported by `__init__.py` through a sorted `__all__`. The convention test `exception-exports`
  checks it, not the catalogue test.

### The catalogue test

[`test_catalog.py`](../../../../tests/core/exception/test_catalog.py) walks every exception class of the
package and checks that its name starts with `SE`, that it derives from `SEException`, that its `EXIT_CODE` is `1` or
`2`, that its message is the cause and the action, one sentence per line, each ending with a full stop, that its
`exit_code` is its `EXIT_CODE`, and that its `str` is its message.

## 🕸️ Code graph

![graphify graph of exceptions](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. The hub is `SEException`, which the two roots and the `ExitCode`
enum depend on.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/core/exception
```

## 📁 Structure

```text
src/hscaffold/core/exception/
├── .graphify/          # The code graph of this folder, drawn by readmes.py
├── README.md           # This page
├── __init__.py         # Re-exports the roots through a sorted __all__
├── base_exceptions.py  # SEException, SEError and SEInvalidModelException
└── enums.py            # ExitCode: the exit codes 0, 1, 2 and 130
```

## 🚀 Usage

```python
from hscaffold.core.exception import SEError

raise SEError(
    "The configuration file is missing.",
    "Create hscaffold.yaml in the working folder.",
)
```

The message is the cause, a line break and the action. The command ends with the `exit_code` of the exception.

## ✅ Testing

```bash
uv run pytest tests/core/exception -n 2
```

## 📖 Related documentation

- [REQ-T09-06, errors that say what to do](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md).
- [REQ-T01-06, the engine's code follows SimpleERP's AGENT.md](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md).
- [REQ-T08-03, no credential in a configuration file or a log](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md).
- [I-T01-01, the command line](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md).
- [The repository layout](../../../../docs/specs/03-technical/repository-layout.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
