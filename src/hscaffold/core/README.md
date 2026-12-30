<p align="center">
  <h1 align="center">🧱 <code>core/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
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
| [`packaging/`](packaging/README.md) | The registry listing, a child process whose standard output and standard error are kept apart | [REQ-T01-10](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) |
| [`instruction/`](instruction/README.md) | The base reader of an AI coding tool's instruction files: its rules, includes and enforcers | [UC-F2-02](../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md) |
| [`runnable/`](runnable/README.md) | The bases of every class that runs something | [D36](../../../docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md) |
| [`terminal/`](terminal/README.md) | What the person sees and answers | [T9](../../../docs/specs/03-technical/t09-terminal-experience/README.md) |

## 💼 Business logic

- **One way to do each thing.** Every text file is read and written by the same classes, and every Git call starts the
  same way, so a fix made here holds everywhere.
- **A file is never left half written.** `replace` and `replace_all` write under a temporary name, then rename it into place, and `replace_all` puts the files back when one write fails.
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
    UP --> INST["instruction/: the instruction reader"]
    GIT --> RUN["runnable/: initialise, run, close"]
    CRED --> TERM
    CFG --> EXC["exception/: the roots of the errors"]
    FILE --> EXC
    CFG --> MODEL["model/: the Pydantic models"]
```

1. **A text file is read.** [`TextFile.read`](file/text/text.py) reads the bytes of a file, decodes them as strict UTF-8
   and normalises the text: one leading byte order mark goes, and every line end becomes `\n`. A missing, unreadable
   or non-UTF-8 file raises `SETextFileUnreadable`. `normalise` is public, so that a text that did not come from a file
   gets the same treatment.
2. **A text file is written.** `TextFile.write` writes a normalised text in place, creating the missing parent folders,
   and raises `SETextFileUnwritable` when it cannot. `replace(path, bytes)` writes through a temporary file named
   after the target plus `.hscaffold-tmp`, then renames it with `os.replace`, so a kill never leaves half a file. It
   returns `False` and writes nothing when the file already holds the bytes. `replace_text` does the same for a text.
   `replace_all` replaces several files, all or none: when one write fails, the files already replaced are put back and
   the new ones removed. It never creates a folder, so a missing parent folder is a failure.
3. **A file is removed or cleaned up.** `TextFile.remove` removes one file and ignores a missing one.
   `remove_leftovers(root, files)` removes the temporary files an interrupted run left beside the files it writes, and
   raises `SETextFileLeftoverStuck` when one cannot be removed. `temporary_path` names the temporary file of a path.
4. **A file is compared.** `TextFile.digest` gives `sha256:` and the SHA-256 of some bytes, `digest_of` the same for a
   file read in 64 KiB chunks. Both drop one leading byte order mark and turn CRLF into LF, and keep a lone CR,
   because the hashes already recorded in the manifests of projects depend on it.
5. **Two processes never write at once.** [`FileLock`](file/lock/lock.py) holds one file with `flock` on POSIX and
   `msvcrt.locking` on Windows, through an open handle that the system drops when its holder dies. `try_acquire` takes
   the lock without waiting, `acquire(timeout_s, poll_interval_s)` polls until the timeout, `release` drops it, and
   `held` tells whether this instance holds it. [`IdAllocationLock`](file/lock/id/lock.py) creates the file
   `.ids.lock` of a specifications folder, which must not exist yet, and writes `pid`, host and time in it, for the IDs
   of the specifications. `acquire` retries every 0.05 s for 10 s by default, `holder` reads who has it, and `release`
   removes the file. The two work differently, so they stay two classes. A lock that is not taken raises
   `SELockTimeoutError`, and one whose file cannot be opened `SELockUnavailableError`.
6. **A folder is removed whole.** [`FileTree`](file/tree/tree.py) removes a worktree or the copy of a pack. Git marks its
   object files read-only, which Windows refuses to delete: when `remove` meets a `PermissionError`, it makes the
   content writable (links left alone) and tries again. `discard` does the same for a folder that may be missing, and
   returns `False`, with a warning, when it cannot remove it.
7. **Git is called.** [`GitCommand`](git/command/command.py) is one `AsyncRunnable` per Git call: it starts
   `git -c core.quotepath=false <arguments>` with no standard input and `GIT_TERMINAL_PROMPT=0`, as a list of
   arguments and never through a shell, and keeps the exit code and the raw output. Every call also gets `LC_ALL=C`
   and `LANGUAGE=C`, which no variable given to it can change, so Git's messages are the English texts the code
   recognises (the `fatal:` line `GitProcess` quotes, the failures the worktree retry matches) whatever the machine's
   locale; Git reads file names as bytes, so a name with non-ASCII characters keeps its UTF-8 bytes. `sub_command` names the first argument that is no option, for the logs and messages, `initialize()` only logs (nothing is acquired), `run()` starts Git and waits for it, and `close()` kills a process that still runs, safely when it never started. A missing Git or a timeout raises
   [`SEGitError`](git/exception/git_errors.py), and a non-zero exit code raises nothing there. Its
   [factory](git/command/factory/factory.py), `GitCommandFactory`, builds it with `create()`, which takes the executable, arguments, folder and timeout it was given. [`GitProcess`](git/process/process.py)
   builds and executes one: `call` returns the output as text, `call_bytes` the raw bytes, and both raise `SEGitError`
   with Git's `fatal:` or `error:` line (else the first line of its error output) when the exit code is not zero. `probe` returns the exit code and the
   error text whatever the code. A call may take 120 s.
8. **The configuration, the credentials, the errors, the runnables and the terminal** have a page of their own: the
   [configuration](config/README.md), the [credentials](credential/README.md), the [errors](exception/README.md), the
   [runnables](runnable/README.md) and the [terminal](terminal/README.md).

### The errors of `file/` and `git/`

| Error | Base | Raised when |
| --- | --- | --- |
| `SETextFileError` | `SEError` | Base of the three below |
| `SETextFileUnreadable` | `SETextFileError` | A text file is missing, is a folder, cannot be read or is not UTF-8 |
| `SETextFileUnwritable` | `SETextFileError` | A text file cannot be written, replaced or removed |
| `SETextFileLeftoverStuck` | `SETextFileError` | The temporary file of an interrupted run cannot be removed |
| `SELockError` | `SEError` | Base of the two below |
| `SELockTimeoutError` | `SELockError` | A lock is still held by another holder after its timeout |
| `SELockUnavailableError` | `SELockError` | The file of a lock cannot be created or opened |
| `SEGitError` | `SEError` | Git is missing, cannot start, times out, or `call` meets a non-zero exit code |

Their files are [`text_file_errors.py`](file/text/exception/text_file_errors.py),
[`lock_errors.py`](file/lock/exception/lock_errors.py) and [`git_errors.py`](git/exception/git_errors.py). All of them
end a command with exit code `1`.

## 🕸️ Code graph

![graphify graph of core](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read.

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
├── packaging/              # RegistryListing: a child process with its two outputs apart, and its factory
├── instruction/            # InstructionReader: the rules, includes and enforcers of an AI coding tool's instructions
├── file/
│   ├── lock/               # FileLock: an exclusive lock on one file
│   │   ├── exception/      # lock_errors.py: SELockError, SELockTimeoutError, SELockUnavailableError
│   │   └── id/             # IdAllocationLock: the lock of the specification IDs (lock.py)
│   ├── text/               # TextFile: reads, writes, replaces and digests text files
│   │   └── exception/      # text_file_errors.py: SETextFileError and its three errors
│   └── tree/               # FileTree: removes a folder, its read-only files included
├── git/
│   ├── command/            # command.py: GitCommand, one AsyncRunnable per Git call
│   │   └── factory/        # factory.py: GitCommandFactory
│   ├── exception/          # git_errors.py: SEGitError
│   └── process/            # process.py: GitProcess, with call, call_bytes and probe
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
