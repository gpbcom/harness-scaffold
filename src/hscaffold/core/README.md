<p align="center">
  <h1 align="center">🧱 <code>core/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The foundations</b> of <code>hscaffold</code>: the <b>configuration</b>, the <b>files</b>, the <b>Git</b> calls, the
  <b>credentials</b>, the <b>runnables</b> and the <b>terminal</b> that every other layer stands on.
</p>

> [!NOTE]
> **Status:** every folder below exists. They came together on 2026-12-17, when the code was put in layers
> ([D54](../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`core/` is the lowest layer of code: every other one uses it, and it uses only the [models](../model/README.md). What is
here knows nothing of packs, adapters, tickets or specifications. It sits in the `hscaffold` package of the
[repository layout](../../../docs/specs/03-technical/repository-layout.md).

| Folder | Holds | Specification |
| --- | --- | --- |
| [`config/`](config/README.md) | Reading, validating and writing `harness.yaml` | [T1](../../../docs/specs/03-technical/t01-engine-core/README.md) |
| [`credential/`](credential/README.md) | The OS keyring and the environment variables | [T8](../../../docs/specs/03-technical/t08-credentials-and-safety/README.md) |
| [`exception/`](exception/README.md) | The three roots of the errors, and their exit codes | [T1](../../../docs/specs/03-technical/t01-engine-core/README.md) |
| `file/` | Text files, read, written atomically and digested, and locks between processes | [T7](../../../docs/specs/03-technical/t07-templates-and-managed-files/README.md) |
| `git/` | The Git calls, one runnable each | [T6](../../../docs/specs/03-technical/t06-orchestrator/README.md) |
| [`runnable/`](runnable/README.md) | The bases of every class that runs something | [D36](../../../docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md) |
| [`terminal/`](terminal/README.md) | What the person sees and answers | [T9](../../../docs/specs/03-technical/t09-terminal-experience/README.md) |

## 💼 Business logic

- **One way to do each thing.** Every text file is read and written by the same classes, and every Git call starts the
  same way, so a fix made here holds everywhere.
- **A file is never left half written.** A file is written under a temporary name, then renamed into place.
- **Nothing here depends on a feature.** A layer uses only the ones below it ([D54](../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)).
- **Git never goes through a shell.** A call is a list of arguments, so no file name or branch name can become a command.

## ⚙️ How it works

```mermaid
flowchart TD
    UP["command, module, engine, extension"] --> CFG["config/: harness.yaml"]
    UP --> CRED["credential/: keyring"]
    UP --> TERM["terminal/: output and prompts"]
    UP --> FILE["file/: text and locks"]
    UP --> GIT["git/: the Git calls"]
    CFG --> FILE
    GIT --> RUN["runnable/: initialise, run, close"]
    CFG --> EXC["exception/: the roots of the errors"]
    FILE --> EXC
    CFG --> MODEL["model/: the Pydantic models"]
```

1. **A file is read and written.** [`TextFile`](file/text/text.py) does everything that touches a text file. `read` and
   `write` take the text of a template or a managed file. `replace` writes through a temporary name and a rename, and
   `replace_all` writes several files, all or none. `remove_leftovers` removes what an interrupted step left.
2. **A file is compared.** `TextFile.digest` and `TextFile.digest_of` give the digest the manifest records.
3. **Two processes never write at once.** [`FileLock`](file/lock/lock.py) holds one file, and the operating system
   releases it when its holder dies. [`IdAllocationLock`](file/lock/id/lock.py) creates a file that must not exist yet,
   for the IDs of the specifications. The two work differently, so they stay two classes.
4. **A folder is removed whole.** [`FileTree`](file/tree/tree.py) removes a worktree or the copy of a pack. Git marks its
   object files read-only, which Windows refuses to delete, so it makes them writable first.
5. **Git is called.** [`command.py`](git/command/command.py) is one Git call, built by its
   [factory](git/command/factory/factory.py), and [`process.py`](git/process/process.py) runs it and reads its answer. A
   call that fails raises [`SEGitError`](git/exception/git_errors.py).
6. **The rest has its own page:** the [configuration](config/README.md), the [credentials](credential/README.md), the
   [errors](exception/README.md), the [runnables](runnable/README.md) and the [terminal](terminal/README.md).

## 🕸️ Code graph

![graphify graph of core](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. The [graph report](.graphify/GRAPH_REPORT.md) lists its
communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/core
```

## 📁 Structure

```text
src/hscaffold/core/
├── .graphify/              # The code graph of this folder, drawn by readmes.py
├── README.md               # This page
├── __init__.py             # Makes the package importable
├── config/                 # HarnessConfigFile: harness.yaml
├── credential/             # The credential store: keyring and environment variables
├── exception/              # SEException, SEError, SEInvalidModelException and the exit codes
├── file/
│   ├── lock/               # FileLock: an exclusive lock on one file
│   │   ├── exception/      # The errors of the locks
│   │   └── id/             # IdAllocationLock: the lock of the specification IDs
│   ├── text/               # TextFile: reads, writes, replaces and digests text files
│   │   └── exception/      # The errors of the text files
│   └── tree/               # FileTree: removes a folder, its read-only files included
├── git/
│   ├── command/            # GitCommand: one AsyncRunnable per Git call, and its factory
│   ├── exception/          # SEGitError: a Git call that failed
│   └── process/            # GitProcess: runs Git as a list of arguments
├── runnable/               # Runnable, AsyncRunnable and RunnableFactory
└── terminal/               # Output, prompts, progress, logs, errors and the version
```

## ✅ Testing

The tests are in `tests/core/`, with the same folders. Those of Git run the real `git` on throw-away repositories.

```bash
uv run pytest tests/core -n 2
```

## 📖 Related documentation

- [D54, the engine's code in layers](../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md) and [D37, the models package](../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).
- [The repository layout](../../../docs/specs/03-technical/repository-layout.md).
- [`extension/`](../extension/README.md), [`engine/`](../engine/README.md) and [`module/`](../module/README.md), the layers above.

<p align="center"><sub>Part of <a href="../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
