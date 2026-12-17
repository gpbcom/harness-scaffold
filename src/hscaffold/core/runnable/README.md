<p align="center">
  <h1 align="center">🔁 <code>runnable/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The runnables</b> of <code>hscaffold</code> are the base classes of every piece of work the engine runs: it
  <b>initialises</b>, <b>runs</b> and <b>closes</b> it, and closes it <b>whatever happens</b>. They are SimpleERP's own
  runnable system, built by a <b>generic factory</b>.
</p>

> [!NOTE]
> **Status:** [D36](../../../../docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md) adds
> `BaseRunnable`, `Runnable`, `AsyncRunnable` and the generic `RunnableFactory`. The runnables themselves come with the
> tickets that run something: the orchestrator's agent runs, the generation of `init`, the checks.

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

This folder holds the bases that every class which runs something subclasses, so that each one acquires, works and
releases in the same three steps. Its users are the engine's developers: the orchestrator, the modules and the packs
build their jobs on it. It sits in the `hscaffold` package of the
[repository layout](../../../../docs/specs/03-technical/repository-layout.md), and imports nothing else of the engine.

| Delivers | Specification |
| --- | --- |
| SimpleERP's runnable system and its generic factory, in the engine | [D36](../../../../docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md) |
| The engine's code follows SimpleERP's `AGENT.md`, its lifecycle included | [REQ-T01-06](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md) |

## 💼 Business logic

- **Nothing is left open.** A job that fails half-way through still releases what it took, a worktree, a file or a
  process, because `close` runs whatever happens.
- **A failure is reported, never hidden.** The error is logged with its type, never its text, which might quote a
  secret, then raised unchanged to the caller.
- **One system with SimpleERP.** The engine runs its work exactly as SimpleERP does, so its code reads the same
  ([D36](../../../../docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md)).

## ⚙️ How it works

```mermaid
classDiagram
    direction TB
    class BaseRunnable {
        +logger Logger
    }
    class Runnable {
        +initialize()
        +run()
        +close()
        +execute()
    }
    class AsyncRunnable {
        +initialize() async
        +run() async
        +close() async
        +execute() async
    }
    class RunnableFactory~RunnableT~ {
        +logger Logger
        +create() RunnableT
    }
    BaseRunnable <|-- Runnable
    BaseRunnable <|-- AsyncRunnable
    RunnableFactory ..> Runnable : builds
    RunnableFactory ..> AsyncRunnable : builds
```

1. **The logger.** [`base.py`](base.py) holds `BaseRunnable`, with only the constructor and the logger. A runnable is
   created without a logger, so it makes its own.
2. **The three steps.** [`synchronous.py`](synchronous.py) declares `Runnable`, which declares `initialize`, `run` and `close` as abstract, and `execute` as the one concrete method. Its
   `execute` calls the first two, logs the run at `INFO`, logs a failure at `ERROR` by its type and raises it again, and
   calls `close` in every case. Only an `Exception` is logged: a `KeyboardInterrupt` is not, but `close` still runs. If `close` itself raises, its error replaces the first one.
3. **The asynchronous twin.** [`asynchronous.py`](asynchronous.py) holds `AsyncRunnable`, which does the same with `async` steps, awaited by an
   `async` `execute`. It does not override `Runnable`, because a synchronous and an asynchronous method cannot override
   each other.
4. **The factory.** [`factory/factory.py`](factory/factory.py) is generic over the runnable it
   builds: `RunnableFactory[RunnableT]`, where `RunnableT` is bound to `Runnable` or `AsyncRunnable`. A concrete
   factory takes the runnable's inputs at its own constructor, and `create()` returns a new runnable, not yet
   initialised. It is the only place where a runnable's constructor is called.

## 🕸️ Code graph

![graphify graph of runnables](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/core/runnable
```

## 📁 Structure

```text
src/hscaffold/core/runnable/
├── .graphify/       # The code graph of this folder, drawn by readmes.py
├── README.md        # This page
├── __init__.py      # Makes the package importable
├── asynchronous.py  # AsyncRunnable: the same, asynchronous
├── base.py          # BaseRunnable: the logger of both bases
├── synchronous.py   # Runnable: initialize, run, close and execute
└── factory/
    ├── __init__.py  # Makes the package importable
    └── factory.py   # RunnableFactory[RunnableT]: the generic base of every factory
```

## 🚀 Usage

```python
class ImportJob(Runnable):
    def __init__(self, source: Path, logger: Optional[Logger] = None) -> None:
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.source = source
        self.imported_count = 0

    def initialize(self) -> None: ...
    def run(self) -> None: ...
    def close(self) -> None: ...


class ImportJobFactory(RunnableFactory[ImportJob]):
    def __init__(self, source: Path, logger: Optional[Logger] = None) -> None:
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.source = source

    def create(self) -> ImportJob:
        return ImportJob(self.source)


job = ImportJobFactory(Path("data.csv")).create()
job.execute()
print(job.imported_count)
```

The inputs go to the constructors, and the results are read from the runnable's attributes afterwards.

## ✅ Testing

```bash
uv run pytest tests/core/runnable -n 2
```

## 📖 Related documentation

- [D36, SimpleERP's runnables, generic base classes and boxed banners in the engine](../../../../docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md).
- [REQ-T01-06, the engine's code follows SimpleERP's AGENT.md](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md).
- [The repository layout](../../../../docs/specs/03-technical/repository-layout.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
