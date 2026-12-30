<p align="center">
  <h1 align="center">📦 <code>packaging/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The registry listing</b> of <code>hscaffold</code> is the child process that prints what a tool environment has
  installed, its <b>standard output</b> and its <b>standard error</b> kept <b>apart</b>, so that the packaging of the
  engine can read one without the other.
</p>

> [!NOTE]
> **Status:** this folder holds the registry listing, built by the ticket T9.27. The packaging scripts that use it
> live in the `packaging/` folder at the root of the repository, and the other packaging runnables come with the
> tickets that need them.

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

`packaging/` in `core/` holds the runnables that start a process for the packaging of the engine. Its one user today is
the packaging script of the Python environment, `packaging/pypi/environment.py`, which asks the tool environment for
its registry listing. It sits in the `hscaffold` package of the
[repository layout](../../../docs/specs/03-technical/repository-layout.md), and imports only the
[runnables](../runnable/README.md) of `core/`.

| Delivers | Specification |
| --- | --- |
| A child process that is started, waited for and killed when it still runs, with its two outputs apart | [REQ-T01-10](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) |
| A registry listing whose non-zero exit raises nothing: the code and both outputs are kept for the caller to judge | [REQ-T06-03](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) |
| The layout of the package, with `core/packaging/` beside the other folders of `core/` | [Repository layout](../../../docs/specs/03-technical/repository-layout.md) |

## 💼 Business logic

- **A process is always accounted for.** A listing that is still running when its caller gives up is killed, so no
  stray interpreter outlives the packaging step ([REQ-T01-10](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md)).
- **A failed listing is still a result.** A non-zero exit code raises nothing: the code and both outputs are kept, so
  the caller decides what the failure means ([REQ-T06-03](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md)).
- **Output is never logged.** The two outputs of a listing can hold package names and paths that a person does not
  need in a log, so only the exit code is logged.

## ⚙️ How it works

```mermaid
flowchart LR
    CALLER["packaging/pypi/environment.py"] --> FACTORY["RegistryListingFactory.create()"]
    FACTORY --> LISTING["RegistryListing"]
    LISTING --> INIT["initialize(): logs only"]
    LISTING --> RUN["run(): starts the process"]
    RUN --> OUT["stdout, kept apart"]
    RUN --> ERR["stderr, kept apart"]
    LISTING --> CLOSE["close(): kills a running child"]
```

1. **The factory.** [`RegistryListingFactory`](listing/factory/factory.py) is built with the interpreter of the tool
   environment and the script it runs. Its `create()` returns a new [`RegistryListing`](listing/listing.py), not yet
   run, so one listing is one run.
2. **Initialise.** `initialize()` acquires nothing: the process is started by `run()`. It only logs, at `DEBUG`.
3. **Run.** `run()` starts `interpreter script` with `asyncio.create_subprocess_exec`, never through a shell, with both
   standard output and standard error piped. It waits for the process, decodes each output as UTF-8 with replacement
   characters, and keeps them in `output` and `error_output`. The exit code goes to `exit_code`. A start that fails
   with an `OSError` is logged at `ERROR` by its type and raised again.
4. **Close.** `close()` does nothing when the process never started. When it still runs, it is killed and waited for,
   and a process that has already ended is ignored. `close` is safe after a failed or partial run.
5. **Bounding.** The caller bounds the whole run with `asyncio.wait_for(listing.execute(), timeout_s)`, so a listing
   that hangs is ended by `close`.

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

## 📁 Structure

```text
src/hscaffold/core/packaging/
├── README.md               # This page
├── __init__.py             # Makes the package importable
└── listing/
    ├── __init__.py         # Makes the package importable
    ├── listing.py          # RegistryListing: starts the process, keeps its outputs apart, kills it on close
    └── factory/
        ├── __init__.py     # Makes the package importable
        └── factory.py      # RegistryListingFactory: builds one listing per run
```

## 🚀 Usage

```python
from pathlib import Path

from hscaffold.core.packaging.listing.factory.factory import RegistryListingFactory

listing = RegistryListingFactory(Path(".venv/bin/python"), Path("list_registry.py")).create()
await listing.execute()
print(listing.exit_code, len(listing.output), len(listing.error_output))
```

The interpreter and the script go to the factory, and the results are read from the listing's attributes afterwards.
`execute()` calls `initialize`, `run` and `close` in turn, and closes the process in every case.

## ✅ Testing

```bash
uv run pytest tests/core/packaging -n 2
```

The tests start a real Python interpreter on a throw-away script, so they check the two outputs, the exit code and the
kill of a process that is still running.

## 📖 Related documentation

- [REQ-T01-10, every class that does network input and output, or starts a thread or a process, is a runnable](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md).
- [REQ-T06-03, fixed commands run by the engine, their exit code deciding](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md).
- [The repository layout](../../../docs/specs/03-technical/repository-layout.md).
- [`runnable/`](../runnable/README.md), the bases the listing subclasses, and [`core/`](../README.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
