<p align="center">
  <h1 align="center">📦 <code>packaging/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The packaging runnables</b> of <code>hscaffold</code> are the child process of a packaging step, with its
  <b>standard output</b> and its <b>standard error</b> kept <b>apart</b>, the one <b>download</b> of a file, and the
  <b>registry listing</b> that extends the process. They also run on a machine where the engine is not installed yet.
</p>

> [!NOTE]
> **Status:** this folder holds `PackagingProcess`, the generic child process, `RegistryListing`, which extends it,
> `PackageDownload`, and their factories. The registry listing was built by the ticket T9.27. The packaging scripts that
> use them live in the `packaging/` folder at the root of the repository, and the other packaging runnables come with
> the tickets that need them.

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

`packaging/` in `core/` holds the runnables that start a process, or open a network address, for the packaging of the
engine. Its users are the packaging scripts of `packaging/` at the root of the repository: the packaging script of the
Python environment, `packaging/pypi/environment.py`, which asks the tool environment for its registry listing, and the
installer of the marketplace bundle, `packaging/marketplaces/wheel.py`, which downloads the engine's wheel and installs
it. It sits in the `hscaffold` package of the [repository layout](../../../docs/specs/03-technical/repository-layout.md),
and imports only the [runnables](../runnable/README.md) of `core/`, and the standard library.

| Delivers | Specification |
| --- | --- |
| A child process that is started, waited for and killed when it still runs, with its two outputs apart | [REQ-T01-10](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) |
| A download of a file from a web address, one run per file, that is never logged with its address | [REQ-T01-10](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) |
| A registry listing whose non-zero exit raises nothing: the code and both outputs are kept for the caller to judge | [REQ-T06-03](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) |
| One plugin bundle whose installer runs before the engine exists | [REQ-T10-09](../../../docs/specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md) |
| The layout of the package, with `core/packaging/` beside the other folders of `core/` | [Repository layout](../../../docs/specs/03-technical/repository-layout.md) |

## 💼 Business logic

- **A process is always accounted for.** A process that is still running when its caller gives up is killed, so no
  stray interpreter outlives the packaging step ([REQ-T01-10](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md)).
- **A failed listing is still a result.** A non-zero exit code raises nothing: the code and both outputs are kept, so
  the caller decides what the failure means ([REQ-T06-03](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md)).
- **Output and addresses are never logged.** The two outputs of a process can hold package names and paths that a person
  does not need in a log, so only the exit code is logged. A download address may hold a token, so it is not logged
  either.
- **The installer needs no engine.** The packaging runnables import only the standard library and `core/runnable`, so
  the installer of the marketplace bundle can run them on a machine where the engine is not installed yet
  ([REQ-T10-09](../../../docs/specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    LIST_CALLER["packaging/pypi/environment.py"] --> LIST_FACTORY["RegistryListingFactory.create()"]
    LIST_FACTORY --> LISTING["RegistryListing"]
    INSTALL_CALLER["packaging/marketplaces/wheel.py"] --> DOWNLOAD_FACTORY["PackageDownloadFactory.create()"]
    INSTALL_CALLER --> PROCESS_FACTORY["PackagingProcessFactory.create()"]
    DOWNLOAD_FACTORY --> DOWNLOAD["PackageDownload"]
    PROCESS_FACTORY --> PROCESS["PackagingProcess"]
    LISTING -.->|extends| PROCESS
    PROCESS --> OUT["stdout, kept apart"]
    PROCESS --> ERR["stderr, kept apart"]
    PROCESS --> CLOSE["close(): kills a running child"]
    DOWNLOAD --> FILE["the file, in chunks"]
```

1. **The factories.** Each runnable has its factory, which is built with what the run needs and whose `create()`
   returns a new runnable, not yet run, so one run is one runnable. `RegistryListingFactory` is built with the
   interpreter of the tool environment and the script it runs ([`listing/factory/factory.py`](listing/factory/factory.py)).
   `PackagingProcessFactory` takes the program and its arguments ([`process/factory/factory.py`](process/factory/factory.py)).
   `PackageDownloadFactory` takes the address, the path, the timeout and the chunk size
   ([`download/factory/factory.py`](download/factory/factory.py)).
2. **Initialise.** `initialize()` acquires nothing for a process: it is started by `run()`. It only logs, at `DEBUG`.
   A download opens its answer in `initialize()`, so that it is closed whatever happens afterwards.
3. **The process runs.** `PackagingProcess.run()` starts its arguments with `asyncio.create_subprocess_exec`, never
   through a shell, with both standard output and standard error piped. It waits for the process, decodes each output as
   UTF-8 with replacement characters, and keeps them in `output` and `error_output`. The exit code goes to `exit_code`.
   A start that fails with an `OSError` is logged at `ERROR` by its type and raised again
   ([`process/process.py`](process/process.py)).
4. **The listing extends the process.** `RegistryListing` subclasses `PackagingProcess`, and runs `interpreter script`
   with the same rules ([`listing/listing.py`](listing/listing.py)).
5. **The download runs.** `PackageDownload.run()` copies the answer to the path in chunks, each read bounded by the
   download's timeout. It raises `OSError` when the answer ends before its announced length, and the partial file
   stays at the path ([`download/download.py`](download/download.py)).
6. **Close.** `close()` does nothing when the process never started. When it still runs, it is killed and waited for,
   and a process that has already ended is ignored. `close` is safe after a failed or partial run.
7. **Bounding.** The caller bounds the whole run with `asyncio.wait_for(runnable.execute(), timeout_s)`, so a run that
   hangs is ended by `close`.

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

## 📁 Structure

```text
src/hscaffold/core/packaging/
├── README.md                    # This page
├── __init__.py                  # Makes the package importable
├── process/
│   ├── __init__.py              # Makes the package importable
│   ├── process.py               # PackagingProcess: the generic child process, its two outputs kept apart
│   └── factory/
│       ├── __init__.py          # Makes the package importable
│       └── factory.py           # PackagingProcessFactory: builds one process per run
├── download/
│   ├── __init__.py              # Makes the package importable
│   ├── download.py              # PackageDownload: one download of a file, in chunks, with a timeout
│   └── factory/
│       ├── __init__.py          # Makes the package importable
│       └── factory.py           # PackageDownloadFactory: builds one download per run
└── listing/
    ├── __init__.py              # Makes the package importable
    ├── listing.py               # RegistryListing: a PackagingProcess that runs the registry listing
    └── factory/
        ├── __init__.py          # Makes the package importable
        └── factory.py           # RegistryListingFactory: builds one listing per run
```

## 🚀 Usage

```python
from pathlib import Path

from hscaffold.core.packaging.listing.factory.factory import RegistryListingFactory
from hscaffold.core.packaging.process.factory.factory import PackagingProcessFactory

listing = RegistryListingFactory(Path(".venv/bin/python"), Path("list_registry.py")).create()
await listing.execute()
print(listing.exit_code, len(listing.output), len(listing.error_output))

process = PackagingProcessFactory(["uv", "tool", "install", "hscaffold"]).create()
await process.execute()
```

The interpreter, the script, the arguments or the address go to the factory, and the results are read from the
runnable's attributes afterwards. `execute()` calls `initialize`, `run` and `close` in turn, and closes the process in
every case.

## ✅ Testing

```bash
uv run pytest tests/core/packaging -n 2
```

The tests are in one folder per runnable: `tests/core/packaging/process/`, `download/` and `listing/`, each with its
`factory/` folder. The process and listing tests start a real Python interpreter on a throw-away script, so they check
the two outputs, the exit code and the kill of a process that is still running. The download tests read from a local
test server, so they check that the file is written whole, that an address the server does not serve is refused, that
an address where nothing listens is reported, and that nothing is written before the run starts.

## 📖 Related documentation

- [REQ-T01-10, every class that does network input and output, or starts a thread or a process, is a runnable](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md).
- [REQ-T06-03, fixed commands run by the engine, their exit code deciding](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md).
- [REQ-T10-09, one plugin bundle for Claude Desktop and ChatGPT desktop](../../../docs/specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md),
  whose installer runs these runnables.
- [The repository layout](../../../docs/specs/03-technical/repository-layout.md).
- [`runnable/`](../runnable/README.md), the bases the runnables subclass, and [`core/`](../README.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
