# 🎫 T9.27: The other runnables: telemetry, the QA proxy probe and the packaging commands

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md)
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)
- [📜 D36: The source project's runnables, generic base classes and boxed banners in the engine](../../specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md)
- [📌 REQ-T01-08: Telemetry, opt-in and off by default](../../specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md)
- [📌 REQ-T06-03: Fixed commands run by the engine, their exit code deciding](../../specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [Architecture](../../technical/architecture.md#managed-files-and-the-orchestrator)
- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.27 moves the last classes that run something outside a runnable onto runnables built by their factories, as criteria 9 to 11 of REQ-T01-10 say:
(1) TelemetryWorker, a synchronous Runnable in module/telemetry/worker/ built by TelemetryWorkerFactory. It owns the one daemon thread that runs TelemetryDelivery, and Telemetry only runs it. Telemetry.delivery stays as that thread, so the existing tests pass unchanged.
(2) ProxyProbe, an AsyncRunnable in module/qa/runner/doctor/probe/ built by ProxyProbeFactory. It sends the CONNECT within the probe timeout, and QaDoctor only runs it and reads its status.
(3) PluginCheck.own_check runs the validator through FixedCommandFactory. FixedCommand's options fit this case: the outputs are merged, it inherits the environment, the timeout comes from asyncio.wait_for, and close kills the program.
(4) ToolEnvironment.listing needs stdout apart from stderr, so FixedCommand does not fit it. It gets a runnable of its own, RegistryListing, an AsyncRunnable built by RegistryListingFactory. It sits in a new core feature, core/packaging/listing/, which mirrors the existing model/core/packaging/freeze/listing/. ToolEnvironment keeps raising CalledProcessError on a non-zero exit.
Wave 1 has seven test-writers, one per behaviour. Seven implementers each depend on their tests: TelemetryWorker before Telemetry, ProxyProbe before QaDoctor, RegistryListing before ToolEnvironment. Four doc-writers then update the READMEs of telemetry, qa, the new core/packaging feature with core/README.md, and packaging with packaging/marketplaces.
No task touches a file an open ticket holds (T9.39, T9.54). The folders tests/packaging/pypi and tests/packaging/marketplace are at 5 of 5 files, so their new tests extend the existing test_environment.py and test_check.py. No .graphify folder and no importers map is owned by any task. The relayed "Yes" was the person's reply to the coordinator about claiming the batch. It asks nothing of the planner, so nothing was changed for it (TKT-19).

## 🧐 Assumptions

- REQ-T01-10 is "proposed, waiting for the owner's confirmation of its (Proposed) items": the names `TelemetryWorker` and `ProxyProbe`, and the `FixedCommand` for the packaging commands, are taken as written there.
- The roadmap row gives criteria 9 to 11. Criterion 12 of REQ-T01-10 (today's behaviour kept) is taken as a constraint on them.
- `TelemetryDelivery` calls `urlopen` itself. The specifications do not say this ticket moves it onto `HttpExchange`, and the row does not name it: the ticket leaves how it sends unchanged.
- The specifications do not say whether `FixedCommand` fits the two packaging commands: the plan reads its options and uses a runnable of their own where they do not fit.
- T9.34 and T9.36 work in areas near this ticket's (`module/qa/`, `packaging/marketplaces/`): the start rule decides what runs at once.
- FixedCommand fits PluginCheck.own_check, so the plan uses it there. Its timeout comes from asyncio.wait_for, after which close kills the program. Stdout and stderr are merged, which is fine because the output is only logged. The program runs in Path.cwd() with the inherited environment. Standard input becomes DEVNULL instead of inherited; a validator is taken not to read stdin.
- FixedCommand does not fit ToolEnvironment.listing: it merges stderr into the output, which would break the JSON the listing prints whenever the listing logs. So the listing gets a runnable of its own, RegistryListing, with RegistryListingFactory. It sits in a new core feature, src/hscaffold/core/packaging/listing/, because the listing's models already live in model/core/packaging/freeze/listing/ and packaging/ scripts are loaded by path, so they cannot hold a factory package of their own.
- TelemetryWorker subclasses the synchronous Runnable, not AsyncRunnable. It is called from synchronous code (record_command), and it starts a thread rather than opening a connection. Its thread still runs the AsyncRunnable TelemetryDelivery through asyncio.run, as today, and the delivery keeps calling urlopen itself (TICKET.md assumption).
- Telemetry keeps its delivery attribute, now the worker's thread, and gains a worker attribute. This way the existing test_guard.py (telemetry.delivery.join) and tests/telemetry pass unchanged, which is the maintainability budget of 0 tests broken.
- ProxyProbe keeps one asyncio.wait_for over connect, write and read, the same timeout as today, so the doctor's timing and output do not change. Its initialize therefore only resets the status, and the connection opens in run.
- A timeout of the tool environment's listing now raises TimeoutError where it raised subprocess.TimeoutExpired. Both end main() with a traceback and exit code 1, and no test or caller catches the old type.
- tests/packaging/pypi and tests/packaging/marketplace are at 5 of 5 Python files, so their new tests extend the existing test_environment.py and test_check.py rather than adding files.
- packaging/README.md and src/hscaffold/core/README.md are free shared files, each given to one doc task only. src/hscaffold/module/README.md and src/hscaffold/README.md are held by T9.39 and treated as containers, so no task changes them.
- Criterion 5 (no thread or subprocess.run left in the four areas) is checked by source-reading tests in the area tests. The convention rule that enforces it everywhere is T9.28's, out of scope.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K10](#k10), [K12](#k12), [K14](#k14) | 4 of 4 |
| 3 | [K09](#k09), [K11](#k11), [K13](#k13), [K17](#k17) | 4 of 4 |
| 4 | [K15](#k15), [K16](#k16), [K18](#k18) | 3 of 3 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of TelemetryWorker and TelemetryWorkerFactory | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests of Telemetry running its worker | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests of ProxyProbe and ProxyProbeFactory | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K04](#k04) Tests of QaDoctor running the proxy probe | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K05](#k05) Tests of RegistryListing and RegistryListingFactory | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K06](#k06) Tests of ToolEnvironment running its listing through RegistryListing | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K07](#k07) Tests of PluginCheck running its own check through FixedCommand | 🧪 test-writer | none | [K14](#k14) |
| 2 | [K08](#k08) TelemetryWorker and TelemetryWorkerFactory | 🐍 implementer | [K01](#k01) | [K09](#k09), [K15](#k15) |
| 2 | [K10](#k10) ProxyProbe and ProxyProbeFactory | 🐍 implementer | [K03](#k03) | [K11](#k11), [K16](#k16) |
| 2 | [K12](#k12) RegistryListing and RegistryListingFactory in core/packaging | 🐍 implementer | [K05](#k05) | [K13](#k13), [K17](#k17) |
| 2 | [K14](#k14) PluginCheck runs its own check through FixedCommand | 🐍 implementer | [K07](#k07) | [K18](#k18) |
| 3 | [K09](#k09) Telemetry runs its worker instead of starting a thread | 🐍 implementer | [K02](#k02), [K08](#k08) | [K15](#k15) |
| 3 | [K11](#k11) QaDoctor only runs the proxy probe | 🐍 implementer | [K04](#k04), [K10](#k10) | [K16](#k16) |
| 3 | [K13](#k13) ToolEnvironment runs its listing through RegistryListing | 🐍 implementer | [K06](#k06), [K12](#k12) | [K18](#k18) |
| 3 | [K17](#k17) README of the new core/packaging feature, and its row in core/README.md | 📝 doc-writer | [K12](#k12) | none |
| 4 | [K15](#k15) README of module/telemetry: the worker | 📝 doc-writer | [K08](#k08), [K09](#k09) | none |
| 4 | [K16](#k16) README of module/qa: the doctor's proxy probe | 📝 doc-writer | [K10](#k10), [K11](#k11) | none |
| 4 | [K18](#k18) READMEs of packaging and packaging/marketplaces: the runnables of the checks | 📝 doc-writer | [K13](#k13), [K14](#k14) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of TelemetryWorker and TelemetryWorkerFactory"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of Telemetry running its worker"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of ProxyProbe and ProxyProbeFactory"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of QaDoctor running the proxy probe"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of RegistryListing and RegistryListingFactory"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of ToolEnvironment running its listing through RegistryListing"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of PluginCheck running its own check through FixedCommand"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>TelemetryWorker and TelemetryWorkerFactory"]:::implementer
    K10["K10 · 🐍 implementer<br/>ProxyProbe and ProxyProbeFactory"]:::implementer
    K12["K12 · 🐍 implementer<br/>RegistryListing and RegistryListingFactory in core/packaging"]:::implementer
    K14["K14 · 🐍 implementer<br/>PluginCheck runs its own check through FixedCommand"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Telemetry runs its worker instead of starting a thread"]:::implementer
    K11["K11 · 🐍 implementer<br/>QaDoctor only runs the proxy probe"]:::implementer
    K13["K13 · 🐍 implementer<br/>ToolEnvironment runs its listing through RegistryListing"]:::implementer
    K17["K17 · 📝 doc-writer<br/>README of the new core/packaging feature, and its row in core/README.md"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K15["K15 · 📝 doc-writer<br/>README of module/telemetry: the worker"]:::doc_writer
    K16["K16 · 📝 doc-writer<br/>README of module/qa: the doctor's proxy probe"]:::doc_writer
    K18["K18 · 📝 doc-writer<br/>READMEs of packaging and packaging/marketplaces: the runnables of the checks"]:::doc_writer
  end
  K01 --> K08
  K03 --> K10
  K05 --> K12
  K07 --> K14
  K02 --> K09
  K08 --> K09
  K04 --> K11
  K10 --> K11
  K06 --> K13
  K12 --> K13
  K12 --> K17
  K08 --> K15
  K09 --> K15
  K10 --> K16
  K11 --> K16
  K13 --> K18
  K14 --> K18
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of TelemetryWorker and TelemetryWorkerFactory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/module/telemetry/worker/test_worker.py`
- `tests/module/telemetry/worker/factory/test_factory.py`

**Done when:** `uv run pytest tests/module/telemetry/worker -n 2` collects both files. Their tests fail only because `hscaffold.module.telemetry.worker` does not exist yet, and `uv run ruff check tests/module/telemetry/worker` is clean.

**Brief:**

Write the tests of the one runnable that owns telemetry's daemon delivery thread, and of its factory. Specifications: criterion 9 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T01-08 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md): a slow or unreachable collector changes neither the duration nor the output. D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md) gives the lifecycle.

Use the real stand-in collector `tests/telemetry/collector/server.py` (`StandInCollector(status=204, delay_s=0.0)`, `start() -> str` address, `close()`, `events()`, and the static `closed_address()`) and a real `TelemetryQueue(project, home)` under `tmp_path` holding some `TelemetryEvent`s (see `tests/module/telemetry/telemetry/test_guard.py` for how events are built). Do not use mocks. Do not write async tests: anything that awaits goes through `asyncio.run`.

test_worker.py, one `TestTelemetryWorker` class:
- `execute()` returns at once even with `StandInCollector(delay_s=3.0)`: assert it takes well under 1 s. `thread` is a started daemon `threading.Thread`, still alive just after `execute()`.
- After `worker.thread.join(timeout=30.0)` the collector got the oldest `event_count` events, those events are dropped from the queue, and any later events stay queued.
- The closed address of `StandInCollector.closed_address()` raises nothing. The thread ends, and the events stay queued.
- `thread` is `None` before `initialize()`. After `initialize()` it is built but not yet alive. `close()` never joins: with a slow collector the thread is still alive after `close()`. `close()` before `initialize()` raises nothing.
- When the delivery cannot even be built or run, the thread target logs one INFO line naming the error type and raises nothing (use caplog on the module logger `hscaffold.module.telemetry.worker.worker`). Example: a queue whose folder is a file.

factory/test_factory.py, one `TestTelemetryWorkerFactory` class: `create()` returns a new `TelemetryWorker` each call, not initialised (`thread is None`), carrying the queue, address, timeout_s and event_count it was given. The factory is a `RunnableFactory`.

Follow AGENT.md's Tests section: one Test class per file, sentence names, no `__init__.py`, Windows-safe.

Interface (the tests and the code meet on it): Module `hscaffold.module.telemetry.worker.worker` (file src/hscaffold/module/telemetry/worker/worker.py):

class TelemetryWorker(hscaffold.core.runnable.synchronous.Runnable):
    """The one runnable that owns the daemon thread delivering the queued telemetry events."""
    Attributes: queue (TelemetryQueue), address (str), timeout_s (Optional[float]), event_count (Optional[int]), thread (Optional[threading.Thread], None until initialize()), logger (Logger).
    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None  # calls super().__init__() with no logger, then self.logger = logger if logger else getLogger(__name__)
    def _deliver(self) -> None  # the thread target: TelemetryDeliveryFactory(self.queue, self.address, self.timeout_s, self.event_count).create(), then asyncio.run(delivery.execute()). It catches every Exception and logs it at INFO as "The delivery thread failed: %s." with type(error).__name__. It never raises.
    def initialize(self) -> None  # builds self.thread = Thread(target=self._deliver, daemon=True), not started. Raises nothing.
    def run(self) -> None  # starts self.thread and returns at once, never waiting for it. Logs DEBUG. Raises nothing.
    def close(self) -> None  # never joins the thread. Safe before or after a failed initialize(). Raises nothing.
    (execute() is inherited from Runnable: initialize, run, then close.)

Module `hscaffold.module.telemetry.worker.factory.factory` (file src/hscaffold/module/telemetry/worker/factory/factory.py):

class TelemetryWorkerFactory(hscaffold.core.runnable.factory.factory.RunnableFactory[TelemetryWorker]):
    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None
    Attributes: queue, address, timeout_s, event_count, logger.
    def create(self) -> TelemetryWorker  # a new worker each call, not initialised, built without passing a logger.

Imports used: TelemetryQueue from hscaffold.module.telemetry.queue.queue, TelemetryDeliveryFactory from hscaffold.module.telemetry.delivery.factory.factory (unchanged: TelemetryDeliveryFactory(queue, address, timeout_s=None, event_count=None, logger=None).create() -> TelemetryDelivery, an AsyncRunnable).

### <a id="k02"></a>K02: Tests of Telemetry running its worker

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/module/telemetry/telemetry/test_worker.py`

**Done when:** `uv run pytest tests/module/telemetry/telemetry/test_worker.py -n 2` collects. Its tests fail only because the worker and its wiring do not exist yet, and `uv run ruff check tests/module/telemetry/telemetry/test_worker.py` is clean.

**Brief:**

Write the tests that show `Telemetry` no longer starts a thread itself: it builds a `TelemetryWorker` through `TelemetryWorkerFactory` and only runs it. Specifications: criteria 9 and 12 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T01-08 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): behaviour as today.

One `TestTelemetryWorkerStart` class in tests/module/telemetry/telemetry/test_worker.py. Build the telemetry the way `tests/module/telemetry/telemetry/test_guard.py` does (copy its `_telemetry` set-up: harness.yaml with `telemetry: true`, granted consent, a console on StringIO with isatty patched, `Telemetry.COLLECTOR_VARIABLE` set to a `StandInCollector` address from `tests/telemetry/collector/server.py`). Do not change test_guard.py or test_decision.py.
- With queued events, a guarded command that calls `record_command("doctor")` leaves `telemetry.worker` as a `TelemetryWorker` and `telemetry.delivery is telemetry.worker.thread`, a daemon thread.
- With `StandInCollector(delay_s=3.0)`, `guard` returns in well under 1 s, with the same exit code and output as with no collector.
- With no queued event, or for the command `telemetry`, `worker` and `delivery` stay `None`.
- The source of src/hscaffold/module/telemetry/telemetry.py (read as text, utf-8) holds no `Thread(`, no `asyncio` and no `TelemetryDeliveryFactory`, and names `TelemetryWorkerFactory`. This is criterion 5: no thread is started there but by the worker.

No mocks, no async tests, sentence names, Windows-safe.

Interface (the tests and the code meet on it): Module `hscaffold.module.telemetry.telemetry` (src/hscaffold/module/telemetry/telemetry.py), class Telemetry (public signatures unchanged: __init__(project=None, home=None, environment=None, console=None, version=None, logger=None), build_event, collector, is_active, record_command, guard, turn_on, turn_off):
    New attribute worker (Optional[TelemetryWorker]): the worker that delivers this run's pending events, None when none started.
    Attribute delivery (Optional[threading.Thread]) is kept: it is worker.thread once the worker ran, else None.
    The private _deliver method is removed. _start_delivery(self, queue: TelemetryQueue, address: str, count: int) -> None builds TelemetryWorkerFactory(queue, address, event_count=count).create(), calls its execute(), then sets self.worker and self.delivery = worker.thread. telemetry.py no longer imports asyncio and no longer calls Thread(...) or TelemetryDeliveryFactory.

Module `hscaffold.module.telemetry.worker.worker` (src/hscaffold/module/telemetry/worker/worker.py):
class TelemetryWorker(hscaffold.core.runnable.synchronous.Runnable):
    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None
    Attributes: queue, address, timeout_s, event_count, thread (Optional[threading.Thread], None until initialize()), logger.
    def initialize(self) -> None  # builds the daemon Thread, not started
    def run(self) -> None  # starts it, never waits
    def close(self) -> None  # never joins

Module `hscaffold.module.telemetry.worker.factory.factory` (src/hscaffold/module/telemetry/worker/factory/factory.py):
class TelemetryWorkerFactory(RunnableFactory[TelemetryWorker]):
    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None
    def create(self) -> TelemetryWorker

### <a id="k03"></a>K03: Tests of ProxyProbe and ProxyProbeFactory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/runner/doctor/probe/test_probe.py`
- `tests/module/qa/runner/doctor/probe/stand_in_proxy.py`
- `tests/module/qa/runner/doctor/probe/factory/test_factory.py`

**Done when:** `uv run pytest tests/module/qa/runner/doctor/probe -n 2` collects. Its tests fail only because `hscaffold.module.qa.runner.doctor.probe` does not exist yet, and `uv run ruff check tests/module/qa/runner/doctor/probe` is clean.

**Brief:**

Write the tests of the runnable that sends the QA doctor's `CONNECT` through the egress proxy, and of its factory. Specifications: criterion 10 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md).

stand_in_proxy.py holds one helper class, `StandInProxy`, a real local server opened with `asyncio.start_server` on 127.0.0.1 port 0. It records the bytes of the request head it receives and answers one scripted line, such as `HTTP/1.1 200 Connection established\r\n\r\n`, `HTTP/1.1 403 Forbidden\r\n\r\n` or `garbage\r\n`, or nothing at all (it stays silent). It is started and closed inside the coroutine of each test.

test_probe.py, one `TestProxyProbe` class. Each test runs one coroutine through `asyncio.run`, with no async test and no mocks:
- A 200 answer gives `status == 200`, and a 403 gives `403`.
- The bytes sent are exactly `CONNECT example.org:443 HTTP/1.1\r\nHost: example.org:443\r\n\r\n`.
- An answer that is not an HTTP status line gives `0`.
- A closed port gives `status == 0`, `execute()` raises nothing, and one WARNING `The probe of <host>:<port> failed: <ErrorType>.` is logged by `hscaffold.module.qa.runner.doctor.probe.probe`.
- A silent proxy with `timeout_s=0.5` gives `0` within about 2 s, raising nothing.
- `status` is `0` before `run()`. `close()` before `initialize()` or after a refused connection raises nothing, and after `execute()` the writer is closed.

factory/test_factory.py, one `TestProxyProbeFactory` class: `create()` returns a new `ProxyProbe` each call, not run (`status == 0`, `writer is None`), carrying proxy_host, proxy_port, host, port and timeout_s.

Interface (the tests and the code meet on it): Module `hscaffold.module.qa.runner.doctor.probe.probe` (src/hscaffold/module/qa/runner/doctor/probe/probe.py):

class ProxyProbe(hscaffold.core.runnable.asynchronous.AsyncRunnable):
    """One CONNECT sent through the egress proxy, and the status it got."""
    Attributes: proxy_host (str), proxy_port (int), host (str), port (int), timeout_s (float), status (int, 0 until a status line is read), writer (Optional[asyncio.StreamWriter], None until connected), logger (Logger).
    def __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None  # super().__init__() with no logger, then its own logger
    async def _exchange(self) -> int  # asyncio.open_connection(proxy_host, proxy_port), keeps self.writer, writes f"CONNECT {host}:{port} HTTP/1.1\r\nHost: {host}:{port}\r\n\r\n" in ascii, drains, reads one line (decoded ascii, errors="replace"). Returns int(second token) when it is digits, else 0.
    async def initialize(self) -> None  # sets status to 0 and logs DEBUG. Raises nothing.
    async def run(self) -> None  # self.status = await asyncio.wait_for(self._exchange(), self.timeout_s). On (TimeoutError, OSError) it logs WARNING "The probe of %s:%d failed: %s." (host, port, type(error).__name__) and leaves status 0. Otherwise it logs DEBUG "The probe of %s:%d got %d.". Raises nothing.
    async def close(self) -> None  # closes self.writer when it is set and not already closing. Safe after a failed or partial initialize or run.

Module `hscaffold.module.qa.runner.doctor.probe.factory.factory` (src/hscaffold/module/qa/runner/doctor/probe/factory/factory.py):

class ProxyProbeFactory(hscaffold.core.runnable.factory.factory.RunnableFactory[ProxyProbe]):
    def __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None
    Attributes: proxy_host, proxy_port, host, port, timeout_s, logger.
    def create(self) -> ProxyProbe  # a new probe each call, built without passing a logger.

### <a id="k04"></a>K04: Tests of QaDoctor running the proxy probe

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/runner/doctor/test_doctor.py`

**Done when:** `uv run pytest tests/module/qa/runner/doctor/test_doctor.py -n 2` collects, and the source test fails until K11 lands. `uv run ruff check tests/module/qa/runner/doctor/test_doctor.py` is clean.

**Brief:**

Write the tests that show `QaDoctor` sends no `CONNECT` itself: it builds a `ProxyProbe` through `ProxyProbeFactory`, runs it and reads its status. Specifications: criteria 10 and 12 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

One `TestQaDoctorProbe` class in tests/module/qa/runner/doctor/test_doctor.py:
- The source of src/hscaffold/module/qa/runner/doctor/doctor.py (read as utf-8 text) holds no `open_connection`, no `wait_for`, no `import asyncio`, no `Thread` and no `subprocess`, and names `ProxyProbeFactory`. This is criterion 5.
- `asyncio.run(doctor._probe(proxy, host, port))` returns 0 for a closed port. The proxy is a real `EgressProxy` built by `EgressProxyFactory(EgressAllowlist(<allowlist file>), host="127.0.0.1").create()`, and the test calls its `initialize()` and `close()` inside the coroutine.
- The same call returns 403 for the refused host of the settings.
- When the allowlisted host is a real local listening socket, `_probe` returns 200.
Build `QaDoctor(project=tmp_path, allowlist=<file>, settings=<RunnerSettings>, runtime=[...])` as tests/e2e/qa/runner/doctor/test_doctor.py does: read its fixtures and allowlist file format, and reuse its stand-in server helper by import where it fits. Do not change the e2e test. No async tests (use asyncio.run), no mocks, Windows-safe.

Interface (the tests and the code meet on it): Module `hscaffold.module.qa.runner.doctor.doctor` (src/hscaffold/module/qa/runner/doctor/doctor.py), class QaDoctor. Its constructor and doctor() are unchanged: __init__(project: Path, allowlist: Optional[Path] = None, settings: Optional[RunnerSettings] = None, console: Optional[TerminalConsole] = None, search_path: Optional[str] = None, runtime: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) and async doctor() -> ExitCode.
    The private _exchange method is removed.
    async def _probe(self, proxy: EgressProxy, host: str, port: int) -> int  # probe = ProxyProbeFactory(proxy.host, proxy.port, host, port, self.settings.probe_timeout_s).create(), await probe.execute(), returns probe.status (0 when nothing usable came back in time). Raises nothing.
    doctor.py no longer imports asyncio.

Module `hscaffold.module.qa.runner.doctor.probe.probe`: class ProxyProbe(AsyncRunnable) with __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None, attribute status (int, 0 until a status line is read), async initialize/run/close. It raises nothing for a refused, silent or timed-out proxy.
Module `hscaffold.module.qa.runner.doctor.probe.factory.factory`: class ProxyProbeFactory(RunnableFactory[ProxyProbe]) with __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None and create(self) -> ProxyProbe.

### <a id="k05"></a>K05: Tests of RegistryListing and RegistryListingFactory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/core/packaging/listing/test_listing.py`
- `tests/core/packaging/listing/factory/test_factory.py`

**Done when:** `uv run pytest tests/core/packaging/listing -n 2` collects. Its tests fail only because `hscaffold.core.packaging.listing` does not exist yet, and `uv run ruff check tests/core/packaging` is clean.

**Brief:**

Write the tests of the runnable that starts the registry listing of the tool environment, with its standard output and its standard error kept apart. FixedCommand merges them, which would break the JSON the listing prints, so the listing needs a runnable of its own. Specifications: criterion 11 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T06-03 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md), and the repository layout (docs/specs/03-technical/repository-layout.md): tests/ mirrors src/.

Use real child processes: `interpreter=Path(sys.executable)` and a small script written under `tmp_path`. Each test runs its coroutine through `asyncio.run`, with no async test and no mocks.

test_listing.py, one `TestRegistryListing` class:
- A script that prints a JSON line to stdout and a line to stderr leaves `output` holding only the stdout text, `error_output` the stderr text, and `exit_code == 0`.
- A script that exits 3 leaves `exit_code == 3` and raises nothing.
- `arguments == [str(interpreter), str(script)]`.
- A script that sleeps 30 s, run as `asyncio.wait_for(listing.execute(), 0.5)`, raises `TimeoutError` within a few seconds, and afterwards `listing.process.returncode is not None` (close killed it).
- An interpreter path that does not exist raises `FileNotFoundError` (an `OSError`) from `execute()`.
- `close()` before `initialize()` raises nothing. `exit_code is None`, `output == ""` and `error_output == ""` before `run()`.

factory/test_factory.py, one `TestRegistryListingFactory` class: `create()` returns a new, not-run `RegistryListing` each call with the given interpreter and script.

Interface (the tests and the code meet on it): Module `hscaffold.core.packaging.listing.listing` (src/hscaffold/core/packaging/listing/listing.py):

class RegistryListing(hscaffold.core.runnable.asynchronous.AsyncRunnable):
    """The child process that prints the registry listing of a tool environment, its two outputs kept apart."""
    Attributes: interpreter (Path), script (Path), arguments (List[str], [str(interpreter), str(script)]), output (str, the decoded stdout, "" until run), error_output (str, the decoded stderr, "" until run), exit_code (Optional[int], None until run), process (Optional[asyncio.subprocess.Process], None until run), logger (Logger).
    def __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None  # super().__init__() with no logger, then its own logger
    async def initialize(self) -> None  # logs DEBUG. Raises nothing.
    async def run(self) -> None  # asyncio.create_subprocess_exec(*self.arguments, stdout=PIPE, stderr=PIPE), with the engine's environment and standard input inherited, never a shell. Then communicate(), decode both outputs as utf-8 with errors="replace", and keep the exit code. A non-zero exit code raises nothing and logs WARNING. Raises OSError when the process cannot be started: it logs ERROR with the error's type name, then raises again unchanged.
    async def close(self) -> None  # kills the process when it is still running (ProcessLookupError ignored), then awaits it. Safe before run().
    Notes: the caller bounds it with asyncio.wait_for(listing.execute(), timeout_s). The outputs are never logged.

Module `hscaffold.core.packaging.listing.factory.factory` (src/hscaffold/core/packaging/listing/factory/factory.py):

class RegistryListingFactory(hscaffold.core.runnable.factory.factory.RunnableFactory[RegistryListing]):
    def __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None
    Attributes: interpreter, script, logger.
    def create(self) -> RegistryListing  # a new listing each call, built without passing a logger.

### <a id="k06"></a>K06: Tests of ToolEnvironment running its listing through RegistryListing

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/packaging/pypi/test_environment.py`

**Done when:** `uv run pytest tests/packaging/pypi/test_environment.py -n 2` runs. The old tests pass, the new ones fail until K13 lands, and `uv run ruff check tests/packaging/pypi/test_environment.py` is clean.

**Brief:**

Extend the existing `TestToolEnvironment` in tests/packaging/pypi/test_environment.py. The folder is at 5 of 5 Python files, so add no file. Every existing test must stay and keep passing as it is (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Specifications: criteria 5, 11 and 12 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T06-03 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md).

Add, under `NOT_WINDOWS` where a shell stand-in is used:
- A stand-in interpreter that writes a line to stderr and then the JSON line to stdout still gives the sorted listing. stderr is never read as JSON.
- A child that exits 3 raises `subprocess.CalledProcessError` whose `returncode == 3`.
- With the loaded module's `ToolEnvironment.TIMEOUT_S` set to 0.5 and a stand-in that sleeps 30 s, `listing()` raises `TimeoutError` within a few seconds.
- The source of packaging/pypi/environment.py holds no `subprocess.run` and names `RegistryListingFactory`. This is criterion 5.
Keep the module loaded by path through `_load()`, as the file does.

Interface (the tests and the code meet on it): Script packaging/pypi/environment.py, loaded by path. Class ToolEnvironment: KIND, LISTING, TIMEOUT_S (ClassVar[float] = 120.0), __init__(folder: Path, logger: Optional[Logger] = None), interpreter() -> Path (raises FileNotFoundError), lists(name: str, kind: Optional[str] = None) -> bool and the static main() -> int are all unchanged.
    def listing(self) -> List[KindListing]  # builds RegistryListingFactory(self.interpreter(), self.LISTING).create() and runs asyncio.run(asyncio.wait_for(listing.execute(), self.TIMEOUT_S)). On a non-zero exit_code it logs ERROR "The listing exited with code %d." and raises subprocess.CalledProcessError(exit_code, listing.arguments, output=listing.output, stderr=listing.error_output). On TimeoutError it logs ERROR and raises again. It parses only listing.output as JSON, into KindListing sorted by kind. Raises: subprocess.CalledProcessError, TimeoutError, FileNotFoundError.
    environment.py no longer calls subprocess.run. It imports subprocess only for CalledProcessError.

Module `hscaffold.core.packaging.listing.listing`: class RegistryListing(AsyncRunnable) with __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None. Attributes: arguments (List[str]), output (str, stdout), error_output (str, stderr), exit_code (Optional[int]), process. initialize/run/close are async. A non-zero exit raises nothing, and close kills a running process.
Module `hscaffold.core.packaging.listing.factory.factory`: class RegistryListingFactory(RunnableFactory[RegistryListing]) with __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None and create(self) -> RegistryListing.

### <a id="k07"></a>K07: Tests of PluginCheck running its own check through FixedCommand

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/packaging/marketplace/test_check.py`

**Done when:** `uv run pytest tests/packaging/marketplace/test_check.py -n 2` runs. The old tests pass, the new ones fail until K14 lands, and `uv run ruff check tests/packaging/marketplace/test_check.py` is clean.

**Brief:**

Extend the existing `TestPluginCheck` in tests/packaging/marketplace/test_check.py. The folder is at 5 of 5 Python files, so add no file. Every existing test, the own-check ones included (they use the `_stand_in` validator on PATH), stays unchanged and passes (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Specifications: criteria 5, 11 and 12 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), and REQ-T06-03 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md): the FixedCommand, its exit code deciding.

Add, under `NOT_WINDOWS`:
- A stand-in validator that sleeps 30 s, with the loaded module's `PluginCheck.TIMEOUT_S` set to 1, makes `own_check()` return `False` within a few seconds and raise nothing.
- A validator that writes to stderr and exits 1 gives `False`. One that writes to stderr and exits 0 gives `True`.
- The source of packaging/marketplaces/check.py holds no `subprocess` and names `FixedCommandFactory`. This is criterion 5.
Keep loading the script by path through `_module()`.

Interface (the tests and the code meet on it): Script packaging/marketplaces/check.py, loaded by path. Class PluginCheck: its constants (TIMEOUT_S: ClassVar[int] = 120 included), __init__(tool: str, folder: Path, version: str, layout: ToolLayout, logger: Optional[Logger] = None), problems() -> List[str], passes() -> bool and the static main() -> int are unchanged.
    def own_check(self) -> Optional[bool]  # command = self.layout.validator.split(), and program = shutil.which(command[0]). With no command or no program it returns None, as today. Otherwise it builds fixed = FixedCommandFactory([program, *command[1:], str(self.folder)], Path.cwd()).create() and runs asyncio.run(asyncio.wait_for(fixed.execute(), self.TIMEOUT_S)). On (SEFixedCommandUnstartable, TimeoutError) it logs WARNING "The own check of %s did not finish: %s." and returns False. When fixed.result is None or result.exit_code != 0 it logs WARNING with the tool and result.output and returns False. Otherwise it logs INFO and returns True. It raises nothing.
    check.py no longer imports subprocess.

Existing engine classes it uses (unchanged): hscaffold.engine.orchestrator.run.command.factory.factory.FixedCommandFactory(argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None), whose create() -> FixedCommand. hscaffold.engine.orchestrator.run.command.command.FixedCommand(AsyncRunnable): execute() leaves result: Optional[FixedCommandResult] (argv, exit_code, output: stdout and stderr merged), and close() kills a running process. hscaffold.engine.orchestrator.run.command.exception.SEFixedCommandUnstartable is raised when the program cannot be found or started.

### <a id="k08"></a>K08: TelemetryWorker and TelemetryWorkerFactory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/telemetry/worker/__init__.py`
- `src/hscaffold/module/telemetry/worker/worker.py`
- `src/hscaffold/module/telemetry/worker/factory/__init__.py`
- `src/hscaffold/module/telemetry/worker/factory/factory.py`

**Done when:** `uv run pytest tests/module/telemetry/worker -n 2` passes, and `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/telemetry/worker` and `uv run mypy src/hscaffold/module/telemetry/worker` are clean.

**Brief:**

Create the one runnable that owns telemetry's daemon delivery thread, and its factory, so that the delivery never holds a command. Specifications: criterion 9 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T01-08 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md), the repository layout (docs/specs/03-technical/repository-layout.md).

Move the thread target of today's `Telemetry._deliver` (src/hscaffold/module/telemetry/telemetry.py, lines 222-246) into `TelemetryWorker._deliver`, keeping its INFO message. Model the factory on src/hscaffold/module/telemetry/delivery/factory/factory.py. Follow AGENT.md fully: banners, Google docstrings with Notes (the thread is a daemon, never joined; it is the only thread the engine starts, REQ-T01-10 criterion 9), lazy logging, loggers never passed. `__init__.py` files are empty. Do not touch telemetry.py: K09 wires it.

Interface (the tests and the code meet on it): Module `hscaffold.module.telemetry.worker.worker` (file src/hscaffold/module/telemetry/worker/worker.py):

class TelemetryWorker(hscaffold.core.runnable.synchronous.Runnable):
    """The one runnable that owns the daemon thread delivering the queued telemetry events."""
    Attributes: queue (TelemetryQueue), address (str), timeout_s (Optional[float]), event_count (Optional[int]), thread (Optional[threading.Thread], None until initialize()), logger (Logger).
    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None  # calls super().__init__() with no logger, then self.logger = logger if logger else getLogger(__name__)
    def _deliver(self) -> None  # the thread target: TelemetryDeliveryFactory(self.queue, self.address, self.timeout_s, self.event_count).create(), then asyncio.run(delivery.execute()). It catches every Exception and logs it at INFO as "The delivery thread failed: %s." with type(error).__name__. It never raises.
    def initialize(self) -> None  # builds self.thread = Thread(target=self._deliver, daemon=True), not started. Raises nothing.
    def run(self) -> None  # starts self.thread and returns at once, never waiting for it. Logs DEBUG. Raises nothing.
    def close(self) -> None  # never joins the thread. Safe before or after a failed initialize(). Raises nothing.
    (execute() is inherited from Runnable: initialize, run, then close.)

Module `hscaffold.module.telemetry.worker.factory.factory` (file src/hscaffold/module/telemetry/worker/factory/factory.py):

class TelemetryWorkerFactory(hscaffold.core.runnable.factory.factory.RunnableFactory[TelemetryWorker]):
    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None
    Attributes: queue, address, timeout_s, event_count, logger.
    def create(self) -> TelemetryWorker  # a new worker each call, not initialised, built without passing a logger.

Imports used: TelemetryQueue from hscaffold.module.telemetry.queue.queue, TelemetryDeliveryFactory from hscaffold.module.telemetry.delivery.factory.factory (unchanged: TelemetryDeliveryFactory(queue, address, timeout_s=None, event_count=None, logger=None).create() -> TelemetryDelivery, an AsyncRunnable).

### <a id="k10"></a>K10: ProxyProbe and ProxyProbeFactory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K11](#k11), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/runner/doctor/probe/__init__.py`
- `src/hscaffold/module/qa/runner/doctor/probe/probe.py`
- `src/hscaffold/module/qa/runner/doctor/probe/factory/__init__.py`
- `src/hscaffold/module/qa/runner/doctor/probe/factory/factory.py`

**Done when:** `uv run pytest tests/module/qa/runner/doctor/probe -n 2` passes, and `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/qa/runner/doctor/probe` and `uv run mypy src/hscaffold/module/qa/runner/doctor/probe` are clean.

**Brief:**

Create the AsyncRunnable that sends the QA doctor's `CONNECT` through the egress proxy and keeps the status it got, and its factory. Specifications: criterion 10 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md), the repository layout (docs/specs/03-technical/repository-layout.md).

Move the logic of `QaDoctor._exchange` and `QaDoctor._probe` (src/hscaffold/module/qa/runner/doctor/doctor.py, lines 180-220) into the probe without changing it: the same request bytes, one `asyncio.wait_for` over the whole exchange with the probe timeout, status 0 on `TimeoutError`/`OSError`, and the same WARNING and DEBUG messages. Model the factory on src/hscaffold/module/qa/runner/egress/proxy/factory/factory.py. Follow AGENT.md: banners, async after sync, Google docstrings with Notes (one timeout over connect, write and read, as before; close is safe after a failed connection), loggers never passed. Do not touch doctor.py: K11 wires it.

Interface (the tests and the code meet on it): Module `hscaffold.module.qa.runner.doctor.probe.probe` (src/hscaffold/module/qa/runner/doctor/probe/probe.py):

class ProxyProbe(hscaffold.core.runnable.asynchronous.AsyncRunnable):
    """One CONNECT sent through the egress proxy, and the status it got."""
    Attributes: proxy_host (str), proxy_port (int), host (str), port (int), timeout_s (float), status (int, 0 until a status line is read), writer (Optional[asyncio.StreamWriter], None until connected), logger (Logger).
    def __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None  # super().__init__() with no logger, then its own logger
    async def _exchange(self) -> int  # asyncio.open_connection(proxy_host, proxy_port), keeps self.writer, writes f"CONNECT {host}:{port} HTTP/1.1\r\nHost: {host}:{port}\r\n\r\n" in ascii, drains, reads one line (decoded ascii, errors="replace"). Returns int(second token) when it is digits, else 0.
    async def initialize(self) -> None  # sets status to 0 and logs DEBUG. Raises nothing.
    async def run(self) -> None  # self.status = await asyncio.wait_for(self._exchange(), self.timeout_s). On (TimeoutError, OSError) it logs WARNING "The probe of %s:%d failed: %s." (host, port, type(error).__name__) and leaves status 0. Otherwise it logs DEBUG "The probe of %s:%d got %d.". Raises nothing.
    async def close(self) -> None  # closes self.writer when it is set and not already closing. Safe after a failed or partial initialize or run.

Module `hscaffold.module.qa.runner.doctor.probe.factory.factory` (src/hscaffold/module/qa/runner/doctor/probe/factory/factory.py):

class ProxyProbeFactory(hscaffold.core.runnable.factory.factory.RunnableFactory[ProxyProbe]):
    def __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None
    Attributes: proxy_host, proxy_port, host, port, timeout_s, logger.
    def create(self) -> ProxyProbe  # a new probe each call, built without passing a logger.

### <a id="k12"></a>K12: RegistryListing and RegistryListingFactory in core/packaging

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K13](#k13), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/packaging/__init__.py`
- `src/hscaffold/core/packaging/listing/__init__.py`
- `src/hscaffold/core/packaging/listing/listing.py`
- `src/hscaffold/core/packaging/listing/factory/__init__.py`
- `src/hscaffold/core/packaging/listing/factory/factory.py`

**Done when:** `uv run pytest tests/core/packaging -n 2` passes, and `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/core/packaging` and `uv run mypy src/hscaffold/core/packaging` are clean.

**Brief:**

Create the AsyncRunnable that starts the registry listing of a tool environment with its stdout and stderr kept apart, and its factory. It goes in a new core feature `core/packaging/`, which mirrors the existing models of `model/core/packaging/freeze/listing/`. The runnable is needed because `FixedCommand` merges stderr into the output and has no timeout of its own, so it does not fit the listing. Specifications: criterion 11 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T06-03 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md), the repository layout (docs/specs/03-technical/repository-layout.md): core is the foundations, and core imports only core and model.

Model it on src/hscaffold/engine/orchestrator/run/command/command.py (start, communicate, close kills) but keep the two pipes apart. Follow AGENT.md: Google docstrings with Notes (never a shell, outputs never logged, the caller bounds it with asyncio.wait_for), log ERROR before re-raising, loggers never passed. `__init__.py` files are empty.

Interface (the tests and the code meet on it): Module `hscaffold.core.packaging.listing.listing` (src/hscaffold/core/packaging/listing/listing.py):

class RegistryListing(hscaffold.core.runnable.asynchronous.AsyncRunnable):
    """The child process that prints the registry listing of a tool environment, its two outputs kept apart."""
    Attributes: interpreter (Path), script (Path), arguments (List[str], [str(interpreter), str(script)]), output (str, the decoded stdout, "" until run), error_output (str, the decoded stderr, "" until run), exit_code (Optional[int], None until run), process (Optional[asyncio.subprocess.Process], None until run), logger (Logger).
    def __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None  # super().__init__() with no logger, then its own logger
    async def initialize(self) -> None  # logs DEBUG. Raises nothing.
    async def run(self) -> None  # asyncio.create_subprocess_exec(*self.arguments, stdout=PIPE, stderr=PIPE), with the engine's environment and standard input inherited, never a shell. Then communicate(), decode both outputs as utf-8 with errors="replace", and keep the exit code. A non-zero exit code raises nothing and logs WARNING. Raises OSError when the process cannot be started: it logs ERROR with the error's type name, then raises again unchanged.
    async def close(self) -> None  # kills the process when it is still running (ProcessLookupError ignored), then awaits it. Safe before run().
    Notes: the caller bounds it with asyncio.wait_for(listing.execute(), timeout_s). The outputs are never logged.

Module `hscaffold.core.packaging.listing.factory.factory` (src/hscaffold/core/packaging/listing/factory/factory.py):

class RegistryListingFactory(hscaffold.core.runnable.factory.factory.RunnableFactory[RegistryListing]):
    def __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None
    Attributes: interpreter, script, logger.
    def create(self) -> RegistryListing  # a new listing each call, built without passing a logger.

### <a id="k14"></a>K14: PluginCheck runs its own check through FixedCommand

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K07](#k07) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `packaging/marketplaces/check.py`

**Done when:** `uv run pytest tests/packaging/marketplace -n 2` passes, and `uv run ruff check packaging/marketplaces/check.py` and `uv run mypy packaging/marketplaces/check.py` are clean. `grep -n subprocess packaging/marketplaces/check.py` prints nothing.

**Brief:**

Replace the `subprocess.run` of `PluginCheck.own_check` with the engine's `FixedCommand`, built by `FixedCommandFactory`, bounded by `asyncio.wait_for` with `TIMEOUT_S`. FixedCommand's options fit this case: no shell, the program looked up on PATH, the environment inherited, the output merged and only logged, the exit code deciding, close killing a program that outlives the timeout. Specifications: criteria 5, 11 and 12 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T06-03 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Run it in the working folder (`Path.cwd()`), so that a relative plugin folder means what it meant. Keep the lines `main()` prints, its exit codes and the log levels. Update the docstring of `own_check`, and add a class Notes bullet: the tool's check is a FixedCommand. Remove the `subprocess` import.

Interface (the tests and the code meet on it): Script packaging/marketplaces/check.py, loaded by path. Class PluginCheck: its constants (TIMEOUT_S: ClassVar[int] = 120 included), __init__(tool: str, folder: Path, version: str, layout: ToolLayout, logger: Optional[Logger] = None), problems() -> List[str], passes() -> bool and the static main() -> int are unchanged.
    def own_check(self) -> Optional[bool]  # command = self.layout.validator.split(), and program = shutil.which(command[0]). With no command or no program it returns None, as today. Otherwise it builds fixed = FixedCommandFactory([program, *command[1:], str(self.folder)], Path.cwd()).create() and runs asyncio.run(asyncio.wait_for(fixed.execute(), self.TIMEOUT_S)). On (SEFixedCommandUnstartable, TimeoutError) it logs WARNING "The own check of %s did not finish: %s." and returns False. When fixed.result is None or result.exit_code != 0 it logs WARNING with the tool and result.output and returns False. Otherwise it logs INFO and returns True. It raises nothing.
    check.py no longer imports subprocess.

Existing engine classes it uses (unchanged): hscaffold.engine.orchestrator.run.command.factory.factory.FixedCommandFactory(argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None), whose create() -> FixedCommand. hscaffold.engine.orchestrator.run.command.command.FixedCommand(AsyncRunnable): execute() leaves result: Optional[FixedCommandResult] (argv, exit_code, output: stdout and stderr merged), and close() kills a running process. hscaffold.engine.orchestrator.run.command.exception.SEFixedCommandUnstartable is raised when the program cannot be found or started.

### <a id="k09"></a>K09: Telemetry runs its worker instead of starting a thread

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K08](#k08) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/telemetry/telemetry.py`

**Done when:** `uv run pytest tests/module/telemetry tests/telemetry -n 2` passes, and `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/telemetry` and `uv run mypy src/hscaffold/module/telemetry` are clean.

**Brief:**

Change `Telemetry` so that it builds the delivery's `TelemetryWorker` through `TelemetryWorkerFactory` and only runs it. Remove the `Thread(...)` start, the `asyncio.run` and the `_deliver` method from telemetry.py. Keep the `delivery` attribute, now the worker's thread, so that tests/module/telemetry/telemetry/test_guard.py (`telemetry.delivery.join(timeout=30.0)`) and tests/telemetry/ pass unchanged. Specifications: criteria 5, 9 and 12 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T01-08 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Update the class docstring: add `worker` to Attributes, describe `delivery` as the worker's thread, and fit the Notes about the daemon thread to the worker. Every message, exit code and output stays as today: the broad excepts of `record_command` still catch any failure.

Interface (the tests and the code meet on it): Module `hscaffold.module.telemetry.telemetry` (src/hscaffold/module/telemetry/telemetry.py), class Telemetry (public signatures unchanged: __init__(project=None, home=None, environment=None, console=None, version=None, logger=None), build_event, collector, is_active, record_command, guard, turn_on, turn_off):
    New attribute worker (Optional[TelemetryWorker]): the worker that delivers this run's pending events, None when none started.
    Attribute delivery (Optional[threading.Thread]) is kept: it is worker.thread once the worker ran, else None.
    The private _deliver method is removed. _start_delivery(self, queue: TelemetryQueue, address: str, count: int) -> None builds TelemetryWorkerFactory(queue, address, event_count=count).create(), calls its execute(), then sets self.worker and self.delivery = worker.thread. telemetry.py no longer imports asyncio and no longer calls Thread(...) or TelemetryDeliveryFactory.

Module `hscaffold.module.telemetry.worker.worker` (src/hscaffold/module/telemetry/worker/worker.py):
class TelemetryWorker(hscaffold.core.runnable.synchronous.Runnable):
    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None
    Attributes: queue, address, timeout_s, event_count, thread (Optional[threading.Thread], None until initialize()), logger.
    def initialize(self) -> None  # builds the daemon Thread, not started
    def run(self) -> None  # starts it, never waits
    def close(self) -> None  # never joins

Module `hscaffold.module.telemetry.worker.factory.factory` (src/hscaffold/module/telemetry/worker/factory/factory.py):
class TelemetryWorkerFactory(RunnableFactory[TelemetryWorker]):
    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None
    def create(self) -> TelemetryWorker

### <a id="k11"></a>K11: QaDoctor only runs the proxy probe

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K10](#k10) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/runner/doctor/doctor.py`

**Done when:** `uv run pytest tests/module/qa/runner/doctor tests/e2e/qa/runner/doctor -n 2` passes, and `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/qa/runner/doctor` and `uv run mypy src/hscaffold/module/qa/runner/doctor` are clean.

**Brief:**

Change `QaDoctor` so that its `_probe` builds a `ProxyProbe` through `ProxyProbeFactory`, runs it and returns its status. Remove `_exchange` and the `asyncio` import, so that doctor.py opens no connection itself. Specifications: criteria 5, 10 and 12 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

The console lines, the exit codes and the `doctor()` flow stay exactly as today. Update the docstring of `_probe` (Returns: the probe's status, 0 when nothing usable came back in time) and add a Notes bullet to the class: the CONNECT is sent by `ProxyProbe`.

Interface (the tests and the code meet on it): Module `hscaffold.module.qa.runner.doctor.doctor` (src/hscaffold/module/qa/runner/doctor/doctor.py), class QaDoctor. Its constructor and doctor() are unchanged: __init__(project: Path, allowlist: Optional[Path] = None, settings: Optional[RunnerSettings] = None, console: Optional[TerminalConsole] = None, search_path: Optional[str] = None, runtime: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) and async doctor() -> ExitCode.
    The private _exchange method is removed.
    async def _probe(self, proxy: EgressProxy, host: str, port: int) -> int  # probe = ProxyProbeFactory(proxy.host, proxy.port, host, port, self.settings.probe_timeout_s).create(), await probe.execute(), returns probe.status (0 when nothing usable came back in time). Raises nothing.
    doctor.py no longer imports asyncio.

Module `hscaffold.module.qa.runner.doctor.probe.probe`: class ProxyProbe(AsyncRunnable) with __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None, attribute status (int, 0 until a status line is read), async initialize/run/close. It raises nothing for a refused, silent or timed-out proxy.
Module `hscaffold.module.qa.runner.doctor.probe.factory.factory`: class ProxyProbeFactory(RunnableFactory[ProxyProbe]) with __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None and create(self) -> ProxyProbe.

### <a id="k13"></a>K13: ToolEnvironment runs its listing through RegistryListing

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K12](#k12) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `packaging/pypi/environment.py`

**Done when:** `uv run pytest tests/packaging/pypi -n 2` passes, and `uv run ruff check packaging/pypi/environment.py` and `uv run mypy packaging/pypi/environment.py` are clean. `grep -n 'subprocess.run' packaging/pypi/environment.py` prints nothing.

**Brief:**

Replace the `subprocess.run` of `ToolEnvironment.listing` with a `RegistryListing` built by `RegistryListingFactory`, bounded by `asyncio.wait_for` with `TIMEOUT_S`. Keep every outward behaviour: the JSON is read from stdout only, a non-zero exit raises `subprocess.CalledProcessError` after the same ERROR log, and `main()` keeps its output and exit codes. Specifications: criteria 5, 11 and 12 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T06-03 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

The file stays a script loaded by path that imports `hscaffold` absolutely. Update the docstrings: Raises of `listing` (CalledProcessError, TimeoutError, FileNotFoundError), and a class Notes bullet saying the program is started by `RegistryListing` and why FixedCommand does not fit (stderr merged into the output).

Interface (the tests and the code meet on it): Script packaging/pypi/environment.py, loaded by path. Class ToolEnvironment: KIND, LISTING, TIMEOUT_S (ClassVar[float] = 120.0), __init__(folder: Path, logger: Optional[Logger] = None), interpreter() -> Path (raises FileNotFoundError), lists(name: str, kind: Optional[str] = None) -> bool and the static main() -> int are all unchanged.
    def listing(self) -> List[KindListing]  # builds RegistryListingFactory(self.interpreter(), self.LISTING).create() and runs asyncio.run(asyncio.wait_for(listing.execute(), self.TIMEOUT_S)). On a non-zero exit_code it logs ERROR "The listing exited with code %d." and raises subprocess.CalledProcessError(exit_code, listing.arguments, output=listing.output, stderr=listing.error_output). On TimeoutError it logs ERROR and raises again. It parses only listing.output as JSON, into KindListing sorted by kind. Raises: subprocess.CalledProcessError, TimeoutError, FileNotFoundError.
    environment.py no longer calls subprocess.run. It imports subprocess only for CalledProcessError.

Module `hscaffold.core.packaging.listing.listing`: class RegistryListing(AsyncRunnable) with __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None. Attributes: arguments (List[str]), output (str, stdout), error_output (str, stderr), exit_code (Optional[int]), process. initialize/run/close are async. A non-zero exit raises nothing, and close kills a running process.
Module `hscaffold.core.packaging.listing.factory.factory`: class RegistryListingFactory(RunnableFactory[RegistryListing]) with __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None and create(self) -> RegistryListing.

### <a id="k17"></a>K17: README of the new core/packaging feature, and its row in core/README.md

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/packaging/README.md`
- `src/hscaffold/core/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/packaging` prints nothing, and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core` prints nothing.

**Brief:**

Write src/hscaffold/core/packaging/README.md for the new core feature. Give it the shape of the readme skill (.claude/skills/readme/) and of a sibling such as src/hscaffold/core/runnable/README.md: header, status, table of contents, overview, how it works with a Mermaid diagram of `RegistryListingFactory` → `RegistryListing` (initialize, run with stdout and stderr apart, close killing a running child) as used by `packaging/pypi/environment.py`, the structure, usage, testing (`uv run pytest tests/core/packaging -n 2`) and related documentation. Its code-graph section reads `> No code graph: <why>` (graphs are drawn per phase, TKT-29). Then add the `packaging/` row to src/hscaffold/core/README.md wherever it lists the core features. Specifications to link: criterion 11 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T06-03 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), and the repository layout (docs/specs/03-technical/repository-layout.md). British English, no `.graphify/`.

### <a id="k15"></a>K15: README of module/telemetry: the worker

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K08](#k08), [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/telemetry/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/telemetry` prints nothing.

**Brief:**

Update src/hscaffold/module/telemetry/README.md for the new `worker/` folder. In How it works, the daemon thread is now owned by `TelemetryWorker`, built by `TelemetryWorkerFactory`, the only class of the engine that starts a thread (criterion 9 of REQ-T01-10, docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md). Update the Mermaid diagram node of the thread, step 4, the Structure tree (`worker/` and `worker/factory/`) and the Delivers table (a REQ-T01-10 row). Keep REQ-T01-08 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) as the source of the behaviour. Keep the readme skill's shape (.claude/skills/readme/) and British English. Leave the graph section's image and counts as they are: no `.graphify/` is drawn or changed (TKT-29).

### <a id="k16"></a>K16: README of module/qa: the doctor's proxy probe

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K10](#k10), [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/qa` prints nothing.

**Brief:**

Update src/hscaffold/module/qa/README.md where it describes the QA doctor and the runner's folders. The doctor's `CONNECT` through the egress proxy is now sent by `ProxyProbe`, an AsyncRunnable in `runner/doctor/probe/` built by `ProxyProbeFactory`, and `QaDoctor` only runs it (criterion 10 of REQ-T01-10, docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md, and D59, docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md). Add it to the Structure tree and to the prose or diagram of how the doctor works. Keep the readme skill's shape (.claude/skills/readme/) and British English. Do not touch any `.graphify/` (TKT-29).

### <a id="k18"></a>K18: READMEs of packaging and packaging/marketplaces: the runnables of the checks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K13](#k13), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `packaging/README.md`
- `packaging/marketplaces/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder packaging/marketplaces` prints nothing, and `python3 .claude/scripts/docs/readmes.py check --folder packaging` prints nothing.

**Brief:**

Update packaging/marketplaces/README.md where it describes `check.py`: the tool's own plugin check now runs as the engine's `FixedCommand` (built by `FixedCommandFactory`, bounded by its 120 s timeout, its exit code deciding). Update packaging/README.md where it describes `pypi/environment.py`: the registry listing of the installed tool now runs as `RegistryListing` of `hscaffold.core.packaging.listing`, built by its factory, its stdout read as JSON and its stderr kept apart. Specifications to link: criterion 11 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) and REQ-T06-03 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md). The commands, outputs and exit codes are unchanged (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Keep the readme skill's shape and British English, and do not touch any `.graphify/` (TKT-29).

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of TelemetryWorker and TelemetryWorkerFactory",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/telemetry/worker/test_worker.py",
      "tests/module/telemetry/worker/factory/test_factory.py"
    ],
    "brief": "Write the tests of the one runnable that owns telemetry's daemon delivery thread, and of its factory. Specifications: criterion 9 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T01-08 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md): a slow or unreachable collector changes neither the duration nor the output. D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md) gives the lifecycle.\n\nUse the real stand-in collector `tests/telemetry/collector/server.py` (`StandInCollector(status=204, delay_s=0.0)`, `start() -> str` address, `close()`, `events()`, and the static `closed_address()`) and a real `TelemetryQueue(project, home)` under `tmp_path` holding some `TelemetryEvent`s (see `tests/module/telemetry/telemetry/test_guard.py` for how events are built). Do not use mocks. Do not write async tests: anything that awaits goes through `asyncio.run`.\n\ntest_worker.py, one `TestTelemetryWorker` class:\n- `execute()` returns at once even with `StandInCollector(delay_s=3.0)`: assert it takes well under 1 s. `thread` is a started daemon `threading.Thread`, still alive just after `execute()`.\n- After `worker.thread.join(timeout=30.0)` the collector got the oldest `event_count` events, those events are dropped from the queue, and any later events stay queued.\n- The closed address of `StandInCollector.closed_address()` raises nothing. The thread ends, and the events stay queued.\n- `thread` is `None` before `initialize()`. After `initialize()` it is built but not yet alive. `close()` never joins: with a slow collector the thread is still alive after `close()`. `close()` before `initialize()` raises nothing.\n- When the delivery cannot even be built or run, the thread target logs one INFO line naming the error type and raises nothing (use caplog on the module logger `hscaffold.module.telemetry.worker.worker`). Example: a queue whose folder is a file.\n\nfactory/test_factory.py, one `TestTelemetryWorkerFactory` class: `create()` returns a new `TelemetryWorker` each call, not initialised (`thread is None`), carrying the queue, address, timeout_s and event_count it was given. The factory is a `RunnableFactory`.\n\nFollow AGENT.md's Tests section: one Test class per file, sentence names, no `__init__.py`, Windows-safe.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.telemetry.worker.worker` (file src/hscaffold/module/telemetry/worker/worker.py):\n\nclass TelemetryWorker(hscaffold.core.runnable.synchronous.Runnable):\n    \"\"\"The one runnable that owns the daemon thread delivering the queued telemetry events.\"\"\"\n    Attributes: queue (TelemetryQueue), address (str), timeout_s (Optional[float]), event_count (Optional[int]), thread (Optional[threading.Thread], None until initialize()), logger (Logger).\n    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None  # calls super().__init__() with no logger, then self.logger = logger if logger else getLogger(__name__)\n    def _deliver(self) -> None  # the thread target: TelemetryDeliveryFactory(self.queue, self.address, self.timeout_s, self.event_count).create(), then asyncio.run(delivery.execute()). It catches every Exception and logs it at INFO as \"The delivery thread failed: %s.\" with type(error).__name__. It never raises.\n    def initialize(self) -> None  # builds self.thread = Thread(target=self._deliver, daemon=True), not started. Raises nothing.\n    def run(self) -> None  # starts self.thread and returns at once, never waiting for it. Logs DEBUG. Raises nothing.\n    def close(self) -> None  # never joins the thread. Safe before or after a failed initialize(). Raises nothing.\n    (execute() is inherited from Runnable: initialize, run, then close.)\n\nModule `hscaffold.module.telemetry.worker.factory.factory` (file src/hscaffold/module/telemetry/worker/factory/factory.py):\n\nclass TelemetryWorkerFactory(hscaffold.core.runnable.factory.factory.RunnableFactory[TelemetryWorker]):\n    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None\n    Attributes: queue, address, timeout_s, event_count, logger.\n    def create(self) -> TelemetryWorker  # a new worker each call, not initialised, built without passing a logger.\n\nImports used: TelemetryQueue from hscaffold.module.telemetry.queue.queue, TelemetryDeliveryFactory from hscaffold.module.telemetry.delivery.factory.factory (unchanged: TelemetryDeliveryFactory(queue, address, timeout_s=None, event_count=None, logger=None).create() -> TelemetryDelivery, an AsyncRunnable).",
    "done_when": "`uv run pytest tests/module/telemetry/worker -n 2` collects both files. Their tests fail only because `hscaffold.module.telemetry.worker` does not exist yet, and `uv run ruff check tests/module/telemetry/worker` is clean.",
    "interface": "Module `hscaffold.module.telemetry.worker.worker` (file src/hscaffold/module/telemetry/worker/worker.py):\n\nclass TelemetryWorker(hscaffold.core.runnable.synchronous.Runnable):\n    \"\"\"The one runnable that owns the daemon thread delivering the queued telemetry events.\"\"\"\n    Attributes: queue (TelemetryQueue), address (str), timeout_s (Optional[float]), event_count (Optional[int]), thread (Optional[threading.Thread], None until initialize()), logger (Logger).\n    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None  # calls super().__init__() with no logger, then self.logger = logger if logger else getLogger(__name__)\n    def _deliver(self) -> None  # the thread target: TelemetryDeliveryFactory(self.queue, self.address, self.timeout_s, self.event_count).create(), then asyncio.run(delivery.execute()). It catches every Exception and logs it at INFO as \"The delivery thread failed: %s.\" with type(error).__name__. It never raises.\n    def initialize(self) -> None  # builds self.thread = Thread(target=self._deliver, daemon=True), not started. Raises nothing.\n    def run(self) -> None  # starts self.thread and returns at once, never waiting for it. Logs DEBUG. Raises nothing.\n    def close(self) -> None  # never joins the thread. Safe before or after a failed initialize(). Raises nothing.\n    (execute() is inherited from Runnable: initialize, run, then close.)\n\nModule `hscaffold.module.telemetry.worker.factory.factory` (file src/hscaffold/module/telemetry/worker/factory/factory.py):\n\nclass TelemetryWorkerFactory(hscaffold.core.runnable.factory.factory.RunnableFactory[TelemetryWorker]):\n    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None\n    Attributes: queue, address, timeout_s, event_count, logger.\n    def create(self) -> TelemetryWorker  # a new worker each call, not initialised, built without passing a logger.\n\nImports used: TelemetryQueue from hscaffold.module.telemetry.queue.queue, TelemetryDeliveryFactory from hscaffold.module.telemetry.delivery.factory.factory (unchanged: TelemetryDeliveryFactory(queue, address, timeout_s=None, event_count=None, logger=None).create() -> TelemetryDelivery, an AsyncRunnable).",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of Telemetry running its worker",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/telemetry/telemetry/test_worker.py"
    ],
    "brief": "Write the tests that show `Telemetry` no longer starts a thread itself: it builds a `TelemetryWorker` through `TelemetryWorkerFactory` and only runs it. Specifications: criteria 9 and 12 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T01-08 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): behaviour as today.\n\nOne `TestTelemetryWorkerStart` class in tests/module/telemetry/telemetry/test_worker.py. Build the telemetry the way `tests/module/telemetry/telemetry/test_guard.py` does (copy its `_telemetry` set-up: harness.yaml with `telemetry: true`, granted consent, a console on StringIO with isatty patched, `Telemetry.COLLECTOR_VARIABLE` set to a `StandInCollector` address from `tests/telemetry/collector/server.py`). Do not change test_guard.py or test_decision.py.\n- With queued events, a guarded command that calls `record_command(\"doctor\")` leaves `telemetry.worker` as a `TelemetryWorker` and `telemetry.delivery is telemetry.worker.thread`, a daemon thread.\n- With `StandInCollector(delay_s=3.0)`, `guard` returns in well under 1 s, with the same exit code and output as with no collector.\n- With no queued event, or for the command `telemetry`, `worker` and `delivery` stay `None`.\n- The source of src/hscaffold/module/telemetry/telemetry.py (read as text, utf-8) holds no `Thread(`, no `asyncio` and no `TelemetryDeliveryFactory`, and names `TelemetryWorkerFactory`. This is criterion 5: no thread is started there but by the worker.\n\nNo mocks, no async tests, sentence names, Windows-safe.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.telemetry.telemetry` (src/hscaffold/module/telemetry/telemetry.py), class Telemetry (public signatures unchanged: __init__(project=None, home=None, environment=None, console=None, version=None, logger=None), build_event, collector, is_active, record_command, guard, turn_on, turn_off):\n    New attribute worker (Optional[TelemetryWorker]): the worker that delivers this run's pending events, None when none started.\n    Attribute delivery (Optional[threading.Thread]) is kept: it is worker.thread once the worker ran, else None.\n    The private _deliver method is removed. _start_delivery(self, queue: TelemetryQueue, address: str, count: int) -> None builds TelemetryWorkerFactory(queue, address, event_count=count).create(), calls its execute(), then sets self.worker and self.delivery = worker.thread. telemetry.py no longer imports asyncio and no longer calls Thread(...) or TelemetryDeliveryFactory.\n\nModule `hscaffold.module.telemetry.worker.worker` (src/hscaffold/module/telemetry/worker/worker.py):\nclass TelemetryWorker(hscaffold.core.runnable.synchronous.Runnable):\n    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None\n    Attributes: queue, address, timeout_s, event_count, thread (Optional[threading.Thread], None until initialize()), logger.\n    def initialize(self) -> None  # builds the daemon Thread, not started\n    def run(self) -> None  # starts it, never waits\n    def close(self) -> None  # never joins\n\nModule `hscaffold.module.telemetry.worker.factory.factory` (src/hscaffold/module/telemetry/worker/factory/factory.py):\nclass TelemetryWorkerFactory(RunnableFactory[TelemetryWorker]):\n    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> TelemetryWorker",
    "done_when": "`uv run pytest tests/module/telemetry/telemetry/test_worker.py -n 2` collects. Its tests fail only because the worker and its wiring do not exist yet, and `uv run ruff check tests/module/telemetry/telemetry/test_worker.py` is clean.",
    "interface": "Module `hscaffold.module.telemetry.telemetry` (src/hscaffold/module/telemetry/telemetry.py), class Telemetry (public signatures unchanged: __init__(project=None, home=None, environment=None, console=None, version=None, logger=None), build_event, collector, is_active, record_command, guard, turn_on, turn_off):\n    New attribute worker (Optional[TelemetryWorker]): the worker that delivers this run's pending events, None when none started.\n    Attribute delivery (Optional[threading.Thread]) is kept: it is worker.thread once the worker ran, else None.\n    The private _deliver method is removed. _start_delivery(self, queue: TelemetryQueue, address: str, count: int) -> None builds TelemetryWorkerFactory(queue, address, event_count=count).create(), calls its execute(), then sets self.worker and self.delivery = worker.thread. telemetry.py no longer imports asyncio and no longer calls Thread(...) or TelemetryDeliveryFactory.\n\nModule `hscaffold.module.telemetry.worker.worker` (src/hscaffold/module/telemetry/worker/worker.py):\nclass TelemetryWorker(hscaffold.core.runnable.synchronous.Runnable):\n    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None\n    Attributes: queue, address, timeout_s, event_count, thread (Optional[threading.Thread], None until initialize()), logger.\n    def initialize(self) -> None  # builds the daemon Thread, not started\n    def run(self) -> None  # starts it, never waits\n    def close(self) -> None  # never joins\n\nModule `hscaffold.module.telemetry.worker.factory.factory` (src/hscaffold/module/telemetry/worker/factory/factory.py):\nclass TelemetryWorkerFactory(RunnableFactory[TelemetryWorker]):\n    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> TelemetryWorker",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of ProxyProbe and ProxyProbeFactory",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/runner/doctor/probe/test_probe.py",
      "tests/module/qa/runner/doctor/probe/stand_in_proxy.py",
      "tests/module/qa/runner/doctor/probe/factory/test_factory.py"
    ],
    "brief": "Write the tests of the runnable that sends the QA doctor's `CONNECT` through the egress proxy, and of its factory. Specifications: criterion 10 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md).\n\nstand_in_proxy.py holds one helper class, `StandInProxy`, a real local server opened with `asyncio.start_server` on 127.0.0.1 port 0. It records the bytes of the request head it receives and answers one scripted line, such as `HTTP/1.1 200 Connection established\\r\\n\\r\\n`, `HTTP/1.1 403 Forbidden\\r\\n\\r\\n` or `garbage\\r\\n`, or nothing at all (it stays silent). It is started and closed inside the coroutine of each test.\n\ntest_probe.py, one `TestProxyProbe` class. Each test runs one coroutine through `asyncio.run`, with no async test and no mocks:\n- A 200 answer gives `status == 200`, and a 403 gives `403`.\n- The bytes sent are exactly `CONNECT example.org:443 HTTP/1.1\\r\\nHost: example.org:443\\r\\n\\r\\n`.\n- An answer that is not an HTTP status line gives `0`.\n- A closed port gives `status == 0`, `execute()` raises nothing, and one WARNING `The probe of <host>:<port> failed: <ErrorType>.` is logged by `hscaffold.module.qa.runner.doctor.probe.probe`.\n- A silent proxy with `timeout_s=0.5` gives `0` within about 2 s, raising nothing.\n- `status` is `0` before `run()`. `close()` before `initialize()` or after a refused connection raises nothing, and after `execute()` the writer is closed.\n\nfactory/test_factory.py, one `TestProxyProbeFactory` class: `create()` returns a new `ProxyProbe` each call, not run (`status == 0`, `writer is None`), carrying proxy_host, proxy_port, host, port and timeout_s.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.qa.runner.doctor.probe.probe` (src/hscaffold/module/qa/runner/doctor/probe/probe.py):\n\nclass ProxyProbe(hscaffold.core.runnable.asynchronous.AsyncRunnable):\n    \"\"\"One CONNECT sent through the egress proxy, and the status it got.\"\"\"\n    Attributes: proxy_host (str), proxy_port (int), host (str), port (int), timeout_s (float), status (int, 0 until a status line is read), writer (Optional[asyncio.StreamWriter], None until connected), logger (Logger).\n    def __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None  # super().__init__() with no logger, then its own logger\n    async def _exchange(self) -> int  # asyncio.open_connection(proxy_host, proxy_port), keeps self.writer, writes f\"CONNECT {host}:{port} HTTP/1.1\\r\\nHost: {host}:{port}\\r\\n\\r\\n\" in ascii, drains, reads one line (decoded ascii, errors=\"replace\"). Returns int(second token) when it is digits, else 0.\n    async def initialize(self) -> None  # sets status to 0 and logs DEBUG. Raises nothing.\n    async def run(self) -> None  # self.status = await asyncio.wait_for(self._exchange(), self.timeout_s). On (TimeoutError, OSError) it logs WARNING \"The probe of %s:%d failed: %s.\" (host, port, type(error).__name__) and leaves status 0. Otherwise it logs DEBUG \"The probe of %s:%d got %d.\". Raises nothing.\n    async def close(self) -> None  # closes self.writer when it is set and not already closing. Safe after a failed or partial initialize or run.\n\nModule `hscaffold.module.qa.runner.doctor.probe.factory.factory` (src/hscaffold/module/qa/runner/doctor/probe/factory/factory.py):\n\nclass ProxyProbeFactory(hscaffold.core.runnable.factory.factory.RunnableFactory[ProxyProbe]):\n    def __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None\n    Attributes: proxy_host, proxy_port, host, port, timeout_s, logger.\n    def create(self) -> ProxyProbe  # a new probe each call, built without passing a logger.",
    "done_when": "`uv run pytest tests/module/qa/runner/doctor/probe -n 2` collects. Its tests fail only because `hscaffold.module.qa.runner.doctor.probe` does not exist yet, and `uv run ruff check tests/module/qa/runner/doctor/probe` is clean.",
    "interface": "Module `hscaffold.module.qa.runner.doctor.probe.probe` (src/hscaffold/module/qa/runner/doctor/probe/probe.py):\n\nclass ProxyProbe(hscaffold.core.runnable.asynchronous.AsyncRunnable):\n    \"\"\"One CONNECT sent through the egress proxy, and the status it got.\"\"\"\n    Attributes: proxy_host (str), proxy_port (int), host (str), port (int), timeout_s (float), status (int, 0 until a status line is read), writer (Optional[asyncio.StreamWriter], None until connected), logger (Logger).\n    def __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None  # super().__init__() with no logger, then its own logger\n    async def _exchange(self) -> int  # asyncio.open_connection(proxy_host, proxy_port), keeps self.writer, writes f\"CONNECT {host}:{port} HTTP/1.1\\r\\nHost: {host}:{port}\\r\\n\\r\\n\" in ascii, drains, reads one line (decoded ascii, errors=\"replace\"). Returns int(second token) when it is digits, else 0.\n    async def initialize(self) -> None  # sets status to 0 and logs DEBUG. Raises nothing.\n    async def run(self) -> None  # self.status = await asyncio.wait_for(self._exchange(), self.timeout_s). On (TimeoutError, OSError) it logs WARNING \"The probe of %s:%d failed: %s.\" (host, port, type(error).__name__) and leaves status 0. Otherwise it logs DEBUG \"The probe of %s:%d got %d.\". Raises nothing.\n    async def close(self) -> None  # closes self.writer when it is set and not already closing. Safe after a failed or partial initialize or run.\n\nModule `hscaffold.module.qa.runner.doctor.probe.factory.factory` (src/hscaffold/module/qa/runner/doctor/probe/factory/factory.py):\n\nclass ProxyProbeFactory(hscaffold.core.runnable.factory.factory.RunnableFactory[ProxyProbe]):\n    def __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None\n    Attributes: proxy_host, proxy_port, host, port, timeout_s, logger.\n    def create(self) -> ProxyProbe  # a new probe each call, built without passing a logger.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of QaDoctor running the proxy probe",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/runner/doctor/test_doctor.py"
    ],
    "brief": "Write the tests that show `QaDoctor` sends no `CONNECT` itself: it builds a `ProxyProbe` through `ProxyProbeFactory`, runs it and reads its status. Specifications: criteria 10 and 12 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nOne `TestQaDoctorProbe` class in tests/module/qa/runner/doctor/test_doctor.py:\n- The source of src/hscaffold/module/qa/runner/doctor/doctor.py (read as utf-8 text) holds no `open_connection`, no `wait_for`, no `import asyncio`, no `Thread` and no `subprocess`, and names `ProxyProbeFactory`. This is criterion 5.\n- `asyncio.run(doctor._probe(proxy, host, port))` returns 0 for a closed port. The proxy is a real `EgressProxy` built by `EgressProxyFactory(EgressAllowlist(<allowlist file>), host=\"127.0.0.1\").create()`, and the test calls its `initialize()` and `close()` inside the coroutine.\n- The same call returns 403 for the refused host of the settings.\n- When the allowlisted host is a real local listening socket, `_probe` returns 200.\nBuild `QaDoctor(project=tmp_path, allowlist=<file>, settings=<RunnerSettings>, runtime=[...])` as tests/e2e/qa/runner/doctor/test_doctor.py does: read its fixtures and allowlist file format, and reuse its stand-in server helper by import where it fits. Do not change the e2e test. No async tests (use asyncio.run), no mocks, Windows-safe.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.qa.runner.doctor.doctor` (src/hscaffold/module/qa/runner/doctor/doctor.py), class QaDoctor. Its constructor and doctor() are unchanged: __init__(project: Path, allowlist: Optional[Path] = None, settings: Optional[RunnerSettings] = None, console: Optional[TerminalConsole] = None, search_path: Optional[str] = None, runtime: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) and async doctor() -> ExitCode.\n    The private _exchange method is removed.\n    async def _probe(self, proxy: EgressProxy, host: str, port: int) -> int  # probe = ProxyProbeFactory(proxy.host, proxy.port, host, port, self.settings.probe_timeout_s).create(), await probe.execute(), returns probe.status (0 when nothing usable came back in time). Raises nothing.\n    doctor.py no longer imports asyncio.\n\nModule `hscaffold.module.qa.runner.doctor.probe.probe`: class ProxyProbe(AsyncRunnable) with __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None, attribute status (int, 0 until a status line is read), async initialize/run/close. It raises nothing for a refused, silent or timed-out proxy.\nModule `hscaffold.module.qa.runner.doctor.probe.factory.factory`: class ProxyProbeFactory(RunnableFactory[ProxyProbe]) with __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None and create(self) -> ProxyProbe.",
    "done_when": "`uv run pytest tests/module/qa/runner/doctor/test_doctor.py -n 2` collects, and the source test fails until K11 lands. `uv run ruff check tests/module/qa/runner/doctor/test_doctor.py` is clean.",
    "interface": "Module `hscaffold.module.qa.runner.doctor.doctor` (src/hscaffold/module/qa/runner/doctor/doctor.py), class QaDoctor. Its constructor and doctor() are unchanged: __init__(project: Path, allowlist: Optional[Path] = None, settings: Optional[RunnerSettings] = None, console: Optional[TerminalConsole] = None, search_path: Optional[str] = None, runtime: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) and async doctor() -> ExitCode.\n    The private _exchange method is removed.\n    async def _probe(self, proxy: EgressProxy, host: str, port: int) -> int  # probe = ProxyProbeFactory(proxy.host, proxy.port, host, port, self.settings.probe_timeout_s).create(), await probe.execute(), returns probe.status (0 when nothing usable came back in time). Raises nothing.\n    doctor.py no longer imports asyncio.\n\nModule `hscaffold.module.qa.runner.doctor.probe.probe`: class ProxyProbe(AsyncRunnable) with __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None, attribute status (int, 0 until a status line is read), async initialize/run/close. It raises nothing for a refused, silent or timed-out proxy.\nModule `hscaffold.module.qa.runner.doctor.probe.factory.factory`: class ProxyProbeFactory(RunnableFactory[ProxyProbe]) with __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None and create(self) -> ProxyProbe.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of RegistryListing and RegistryListingFactory",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/packaging/listing/test_listing.py",
      "tests/core/packaging/listing/factory/test_factory.py"
    ],
    "brief": "Write the tests of the runnable that starts the registry listing of the tool environment, with its standard output and its standard error kept apart. FixedCommand merges them, which would break the JSON the listing prints, so the listing needs a runnable of its own. Specifications: criterion 11 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T06-03 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md), and the repository layout (docs/specs/03-technical/repository-layout.md): tests/ mirrors src/.\n\nUse real child processes: `interpreter=Path(sys.executable)` and a small script written under `tmp_path`. Each test runs its coroutine through `asyncio.run`, with no async test and no mocks.\n\ntest_listing.py, one `TestRegistryListing` class:\n- A script that prints a JSON line to stdout and a line to stderr leaves `output` holding only the stdout text, `error_output` the stderr text, and `exit_code == 0`.\n- A script that exits 3 leaves `exit_code == 3` and raises nothing.\n- `arguments == [str(interpreter), str(script)]`.\n- A script that sleeps 30 s, run as `asyncio.wait_for(listing.execute(), 0.5)`, raises `TimeoutError` within a few seconds, and afterwards `listing.process.returncode is not None` (close killed it).\n- An interpreter path that does not exist raises `FileNotFoundError` (an `OSError`) from `execute()`.\n- `close()` before `initialize()` raises nothing. `exit_code is None`, `output == \"\"` and `error_output == \"\"` before `run()`.\n\nfactory/test_factory.py, one `TestRegistryListingFactory` class: `create()` returns a new, not-run `RegistryListing` each call with the given interpreter and script.\n\nInterface (the tests and the code meet on it): Module `hscaffold.core.packaging.listing.listing` (src/hscaffold/core/packaging/listing/listing.py):\n\nclass RegistryListing(hscaffold.core.runnable.asynchronous.AsyncRunnable):\n    \"\"\"The child process that prints the registry listing of a tool environment, its two outputs kept apart.\"\"\"\n    Attributes: interpreter (Path), script (Path), arguments (List[str], [str(interpreter), str(script)]), output (str, the decoded stdout, \"\" until run), error_output (str, the decoded stderr, \"\" until run), exit_code (Optional[int], None until run), process (Optional[asyncio.subprocess.Process], None until run), logger (Logger).\n    def __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None  # super().__init__() with no logger, then its own logger\n    async def initialize(self) -> None  # logs DEBUG. Raises nothing.\n    async def run(self) -> None  # asyncio.create_subprocess_exec(*self.arguments, stdout=PIPE, stderr=PIPE), with the engine's environment and standard input inherited, never a shell. Then communicate(), decode both outputs as utf-8 with errors=\"replace\", and keep the exit code. A non-zero exit code raises nothing and logs WARNING. Raises OSError when the process cannot be started: it logs ERROR with the error's type name, then raises again unchanged.\n    async def close(self) -> None  # kills the process when it is still running (ProcessLookupError ignored), then awaits it. Safe before run().\n    Notes: the caller bounds it with asyncio.wait_for(listing.execute(), timeout_s). The outputs are never logged.\n\nModule `hscaffold.core.packaging.listing.factory.factory` (src/hscaffold/core/packaging/listing/factory/factory.py):\n\nclass RegistryListingFactory(hscaffold.core.runnable.factory.factory.RunnableFactory[RegistryListing]):\n    def __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None\n    Attributes: interpreter, script, logger.\n    def create(self) -> RegistryListing  # a new listing each call, built without passing a logger.",
    "done_when": "`uv run pytest tests/core/packaging/listing -n 2` collects. Its tests fail only because `hscaffold.core.packaging.listing` does not exist yet, and `uv run ruff check tests/core/packaging` is clean.",
    "interface": "Module `hscaffold.core.packaging.listing.listing` (src/hscaffold/core/packaging/listing/listing.py):\n\nclass RegistryListing(hscaffold.core.runnable.asynchronous.AsyncRunnable):\n    \"\"\"The child process that prints the registry listing of a tool environment, its two outputs kept apart.\"\"\"\n    Attributes: interpreter (Path), script (Path), arguments (List[str], [str(interpreter), str(script)]), output (str, the decoded stdout, \"\" until run), error_output (str, the decoded stderr, \"\" until run), exit_code (Optional[int], None until run), process (Optional[asyncio.subprocess.Process], None until run), logger (Logger).\n    def __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None  # super().__init__() with no logger, then its own logger\n    async def initialize(self) -> None  # logs DEBUG. Raises nothing.\n    async def run(self) -> None  # asyncio.create_subprocess_exec(*self.arguments, stdout=PIPE, stderr=PIPE), with the engine's environment and standard input inherited, never a shell. Then communicate(), decode both outputs as utf-8 with errors=\"replace\", and keep the exit code. A non-zero exit code raises nothing and logs WARNING. Raises OSError when the process cannot be started: it logs ERROR with the error's type name, then raises again unchanged.\n    async def close(self) -> None  # kills the process when it is still running (ProcessLookupError ignored), then awaits it. Safe before run().\n    Notes: the caller bounds it with asyncio.wait_for(listing.execute(), timeout_s). The outputs are never logged.\n\nModule `hscaffold.core.packaging.listing.factory.factory` (src/hscaffold/core/packaging/listing/factory/factory.py):\n\nclass RegistryListingFactory(hscaffold.core.runnable.factory.factory.RunnableFactory[RegistryListing]):\n    def __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None\n    Attributes: interpreter, script, logger.\n    def create(self) -> RegistryListing  # a new listing each call, built without passing a logger.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of ToolEnvironment running its listing through RegistryListing",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/pypi/test_environment.py"
    ],
    "brief": "Extend the existing `TestToolEnvironment` in tests/packaging/pypi/test_environment.py. The folder is at 5 of 5 Python files, so add no file. Every existing test must stay and keep passing as it is (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Specifications: criteria 5, 11 and 12 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T06-03 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md).\n\nAdd, under `NOT_WINDOWS` where a shell stand-in is used:\n- A stand-in interpreter that writes a line to stderr and then the JSON line to stdout still gives the sorted listing. stderr is never read as JSON.\n- A child that exits 3 raises `subprocess.CalledProcessError` whose `returncode == 3`.\n- With the loaded module's `ToolEnvironment.TIMEOUT_S` set to 0.5 and a stand-in that sleeps 30 s, `listing()` raises `TimeoutError` within a few seconds.\n- The source of packaging/pypi/environment.py holds no `subprocess.run` and names `RegistryListingFactory`. This is criterion 5.\nKeep the module loaded by path through `_load()`, as the file does.\n\nInterface (the tests and the code meet on it): Script packaging/pypi/environment.py, loaded by path. Class ToolEnvironment: KIND, LISTING, TIMEOUT_S (ClassVar[float] = 120.0), __init__(folder: Path, logger: Optional[Logger] = None), interpreter() -> Path (raises FileNotFoundError), lists(name: str, kind: Optional[str] = None) -> bool and the static main() -> int are all unchanged.\n    def listing(self) -> List[KindListing]  # builds RegistryListingFactory(self.interpreter(), self.LISTING).create() and runs asyncio.run(asyncio.wait_for(listing.execute(), self.TIMEOUT_S)). On a non-zero exit_code it logs ERROR \"The listing exited with code %d.\" and raises subprocess.CalledProcessError(exit_code, listing.arguments, output=listing.output, stderr=listing.error_output). On TimeoutError it logs ERROR and raises again. It parses only listing.output as JSON, into KindListing sorted by kind. Raises: subprocess.CalledProcessError, TimeoutError, FileNotFoundError.\n    environment.py no longer calls subprocess.run. It imports subprocess only for CalledProcessError.\n\nModule `hscaffold.core.packaging.listing.listing`: class RegistryListing(AsyncRunnable) with __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None. Attributes: arguments (List[str]), output (str, stdout), error_output (str, stderr), exit_code (Optional[int]), process. initialize/run/close are async. A non-zero exit raises nothing, and close kills a running process.\nModule `hscaffold.core.packaging.listing.factory.factory`: class RegistryListingFactory(RunnableFactory[RegistryListing]) with __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None and create(self) -> RegistryListing.",
    "done_when": "`uv run pytest tests/packaging/pypi/test_environment.py -n 2` runs. The old tests pass, the new ones fail until K13 lands, and `uv run ruff check tests/packaging/pypi/test_environment.py` is clean.",
    "interface": "Script packaging/pypi/environment.py, loaded by path. Class ToolEnvironment: KIND, LISTING, TIMEOUT_S (ClassVar[float] = 120.0), __init__(folder: Path, logger: Optional[Logger] = None), interpreter() -> Path (raises FileNotFoundError), lists(name: str, kind: Optional[str] = None) -> bool and the static main() -> int are all unchanged.\n    def listing(self) -> List[KindListing]  # builds RegistryListingFactory(self.interpreter(), self.LISTING).create() and runs asyncio.run(asyncio.wait_for(listing.execute(), self.TIMEOUT_S)). On a non-zero exit_code it logs ERROR \"The listing exited with code %d.\" and raises subprocess.CalledProcessError(exit_code, listing.arguments, output=listing.output, stderr=listing.error_output). On TimeoutError it logs ERROR and raises again. It parses only listing.output as JSON, into KindListing sorted by kind. Raises: subprocess.CalledProcessError, TimeoutError, FileNotFoundError.\n    environment.py no longer calls subprocess.run. It imports subprocess only for CalledProcessError.\n\nModule `hscaffold.core.packaging.listing.listing`: class RegistryListing(AsyncRunnable) with __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None. Attributes: arguments (List[str]), output (str, stdout), error_output (str, stderr), exit_code (Optional[int]), process. initialize/run/close are async. A non-zero exit raises nothing, and close kills a running process.\nModule `hscaffold.core.packaging.listing.factory.factory`: class RegistryListingFactory(RunnableFactory[RegistryListing]) with __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None and create(self) -> RegistryListing.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of PluginCheck running its own check through FixedCommand",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/marketplace/test_check.py"
    ],
    "brief": "Extend the existing `TestPluginCheck` in tests/packaging/marketplace/test_check.py. The folder is at 5 of 5 Python files, so add no file. Every existing test, the own-check ones included (they use the `_stand_in` validator on PATH), stays unchanged and passes (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Specifications: criteria 5, 11 and 12 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), and REQ-T06-03 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md): the FixedCommand, its exit code deciding.\n\nAdd, under `NOT_WINDOWS`:\n- A stand-in validator that sleeps 30 s, with the loaded module's `PluginCheck.TIMEOUT_S` set to 1, makes `own_check()` return `False` within a few seconds and raise nothing.\n- A validator that writes to stderr and exits 1 gives `False`. One that writes to stderr and exits 0 gives `True`.\n- The source of packaging/marketplaces/check.py holds no `subprocess` and names `FixedCommandFactory`. This is criterion 5.\nKeep loading the script by path through `_module()`.\n\nInterface (the tests and the code meet on it): Script packaging/marketplaces/check.py, loaded by path. Class PluginCheck: its constants (TIMEOUT_S: ClassVar[int] = 120 included), __init__(tool: str, folder: Path, version: str, layout: ToolLayout, logger: Optional[Logger] = None), problems() -> List[str], passes() -> bool and the static main() -> int are unchanged.\n    def own_check(self) -> Optional[bool]  # command = self.layout.validator.split(), and program = shutil.which(command[0]). With no command or no program it returns None, as today. Otherwise it builds fixed = FixedCommandFactory([program, *command[1:], str(self.folder)], Path.cwd()).create() and runs asyncio.run(asyncio.wait_for(fixed.execute(), self.TIMEOUT_S)). On (SEFixedCommandUnstartable, TimeoutError) it logs WARNING \"The own check of %s did not finish: %s.\" and returns False. When fixed.result is None or result.exit_code != 0 it logs WARNING with the tool and result.output and returns False. Otherwise it logs INFO and returns True. It raises nothing.\n    check.py no longer imports subprocess.\n\nExisting engine classes it uses (unchanged): hscaffold.engine.orchestrator.run.command.factory.factory.FixedCommandFactory(argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None), whose create() -> FixedCommand. hscaffold.engine.orchestrator.run.command.command.FixedCommand(AsyncRunnable): execute() leaves result: Optional[FixedCommandResult] (argv, exit_code, output: stdout and stderr merged), and close() kills a running process. hscaffold.engine.orchestrator.run.command.exception.SEFixedCommandUnstartable is raised when the program cannot be found or started.",
    "done_when": "`uv run pytest tests/packaging/marketplace/test_check.py -n 2` runs. The old tests pass, the new ones fail until K14 lands, and `uv run ruff check tests/packaging/marketplace/test_check.py` is clean.",
    "interface": "Script packaging/marketplaces/check.py, loaded by path. Class PluginCheck: its constants (TIMEOUT_S: ClassVar[int] = 120 included), __init__(tool: str, folder: Path, version: str, layout: ToolLayout, logger: Optional[Logger] = None), problems() -> List[str], passes() -> bool and the static main() -> int are unchanged.\n    def own_check(self) -> Optional[bool]  # command = self.layout.validator.split(), and program = shutil.which(command[0]). With no command or no program it returns None, as today. Otherwise it builds fixed = FixedCommandFactory([program, *command[1:], str(self.folder)], Path.cwd()).create() and runs asyncio.run(asyncio.wait_for(fixed.execute(), self.TIMEOUT_S)). On (SEFixedCommandUnstartable, TimeoutError) it logs WARNING \"The own check of %s did not finish: %s.\" and returns False. When fixed.result is None or result.exit_code != 0 it logs WARNING with the tool and result.output and returns False. Otherwise it logs INFO and returns True. It raises nothing.\n    check.py no longer imports subprocess.\n\nExisting engine classes it uses (unchanged): hscaffold.engine.orchestrator.run.command.factory.factory.FixedCommandFactory(argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None), whose create() -> FixedCommand. hscaffold.engine.orchestrator.run.command.command.FixedCommand(AsyncRunnable): execute() leaves result: Optional[FixedCommandResult] (argv, exit_code, output: stdout and stderr merged), and close() kills a running process. hscaffold.engine.orchestrator.run.command.exception.SEFixedCommandUnstartable is raised when the program cannot be found or started.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "TelemetryWorker and TelemetryWorkerFactory",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/module/telemetry/worker/__init__.py",
      "src/hscaffold/module/telemetry/worker/worker.py",
      "src/hscaffold/module/telemetry/worker/factory/__init__.py",
      "src/hscaffold/module/telemetry/worker/factory/factory.py"
    ],
    "brief": "Create the one runnable that owns telemetry's daemon delivery thread, and its factory, so that the delivery never holds a command. Specifications: criterion 9 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T01-08 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md), the repository layout (docs/specs/03-technical/repository-layout.md).\n\nMove the thread target of today's `Telemetry._deliver` (src/hscaffold/module/telemetry/telemetry.py, lines 222-246) into `TelemetryWorker._deliver`, keeping its INFO message. Model the factory on src/hscaffold/module/telemetry/delivery/factory/factory.py. Follow AGENT.md fully: banners, Google docstrings with Notes (the thread is a daemon, never joined; it is the only thread the engine starts, REQ-T01-10 criterion 9), lazy logging, loggers never passed. `__init__.py` files are empty. Do not touch telemetry.py: K09 wires it.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.telemetry.worker.worker` (file src/hscaffold/module/telemetry/worker/worker.py):\n\nclass TelemetryWorker(hscaffold.core.runnable.synchronous.Runnable):\n    \"\"\"The one runnable that owns the daemon thread delivering the queued telemetry events.\"\"\"\n    Attributes: queue (TelemetryQueue), address (str), timeout_s (Optional[float]), event_count (Optional[int]), thread (Optional[threading.Thread], None until initialize()), logger (Logger).\n    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None  # calls super().__init__() with no logger, then self.logger = logger if logger else getLogger(__name__)\n    def _deliver(self) -> None  # the thread target: TelemetryDeliveryFactory(self.queue, self.address, self.timeout_s, self.event_count).create(), then asyncio.run(delivery.execute()). It catches every Exception and logs it at INFO as \"The delivery thread failed: %s.\" with type(error).__name__. It never raises.\n    def initialize(self) -> None  # builds self.thread = Thread(target=self._deliver, daemon=True), not started. Raises nothing.\n    def run(self) -> None  # starts self.thread and returns at once, never waiting for it. Logs DEBUG. Raises nothing.\n    def close(self) -> None  # never joins the thread. Safe before or after a failed initialize(). Raises nothing.\n    (execute() is inherited from Runnable: initialize, run, then close.)\n\nModule `hscaffold.module.telemetry.worker.factory.factory` (file src/hscaffold/module/telemetry/worker/factory/factory.py):\n\nclass TelemetryWorkerFactory(hscaffold.core.runnable.factory.factory.RunnableFactory[TelemetryWorker]):\n    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None\n    Attributes: queue, address, timeout_s, event_count, logger.\n    def create(self) -> TelemetryWorker  # a new worker each call, not initialised, built without passing a logger.\n\nImports used: TelemetryQueue from hscaffold.module.telemetry.queue.queue, TelemetryDeliveryFactory from hscaffold.module.telemetry.delivery.factory.factory (unchanged: TelemetryDeliveryFactory(queue, address, timeout_s=None, event_count=None, logger=None).create() -> TelemetryDelivery, an AsyncRunnable).",
    "done_when": "`uv run pytest tests/module/telemetry/worker -n 2` passes, and `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/telemetry/worker` and `uv run mypy src/hscaffold/module/telemetry/worker` are clean.",
    "interface": "Module `hscaffold.module.telemetry.worker.worker` (file src/hscaffold/module/telemetry/worker/worker.py):\n\nclass TelemetryWorker(hscaffold.core.runnable.synchronous.Runnable):\n    \"\"\"The one runnable that owns the daemon thread delivering the queued telemetry events.\"\"\"\n    Attributes: queue (TelemetryQueue), address (str), timeout_s (Optional[float]), event_count (Optional[int]), thread (Optional[threading.Thread], None until initialize()), logger (Logger).\n    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None  # calls super().__init__() with no logger, then self.logger = logger if logger else getLogger(__name__)\n    def _deliver(self) -> None  # the thread target: TelemetryDeliveryFactory(self.queue, self.address, self.timeout_s, self.event_count).create(), then asyncio.run(delivery.execute()). It catches every Exception and logs it at INFO as \"The delivery thread failed: %s.\" with type(error).__name__. It never raises.\n    def initialize(self) -> None  # builds self.thread = Thread(target=self._deliver, daemon=True), not started. Raises nothing.\n    def run(self) -> None  # starts self.thread and returns at once, never waiting for it. Logs DEBUG. Raises nothing.\n    def close(self) -> None  # never joins the thread. Safe before or after a failed initialize(). Raises nothing.\n    (execute() is inherited from Runnable: initialize, run, then close.)\n\nModule `hscaffold.module.telemetry.worker.factory.factory` (file src/hscaffold/module/telemetry/worker/factory/factory.py):\n\nclass TelemetryWorkerFactory(hscaffold.core.runnable.factory.factory.RunnableFactory[TelemetryWorker]):\n    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None\n    Attributes: queue, address, timeout_s, event_count, logger.\n    def create(self) -> TelemetryWorker  # a new worker each call, not initialised, built without passing a logger.\n\nImports used: TelemetryQueue from hscaffold.module.telemetry.queue.queue, TelemetryDeliveryFactory from hscaffold.module.telemetry.delivery.factory.factory (unchanged: TelemetryDeliveryFactory(queue, address, timeout_s=None, event_count=None, logger=None).create() -> TelemetryDelivery, an AsyncRunnable).",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "ProxyProbe and ProxyProbeFactory",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/module/qa/runner/doctor/probe/__init__.py",
      "src/hscaffold/module/qa/runner/doctor/probe/probe.py",
      "src/hscaffold/module/qa/runner/doctor/probe/factory/__init__.py",
      "src/hscaffold/module/qa/runner/doctor/probe/factory/factory.py"
    ],
    "brief": "Create the AsyncRunnable that sends the QA doctor's `CONNECT` through the egress proxy and keeps the status it got, and its factory. Specifications: criterion 10 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md), the repository layout (docs/specs/03-technical/repository-layout.md).\n\nMove the logic of `QaDoctor._exchange` and `QaDoctor._probe` (src/hscaffold/module/qa/runner/doctor/doctor.py, lines 180-220) into the probe without changing it: the same request bytes, one `asyncio.wait_for` over the whole exchange with the probe timeout, status 0 on `TimeoutError`/`OSError`, and the same WARNING and DEBUG messages. Model the factory on src/hscaffold/module/qa/runner/egress/proxy/factory/factory.py. Follow AGENT.md: banners, async after sync, Google docstrings with Notes (one timeout over connect, write and read, as before; close is safe after a failed connection), loggers never passed. Do not touch doctor.py: K11 wires it.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.qa.runner.doctor.probe.probe` (src/hscaffold/module/qa/runner/doctor/probe/probe.py):\n\nclass ProxyProbe(hscaffold.core.runnable.asynchronous.AsyncRunnable):\n    \"\"\"One CONNECT sent through the egress proxy, and the status it got.\"\"\"\n    Attributes: proxy_host (str), proxy_port (int), host (str), port (int), timeout_s (float), status (int, 0 until a status line is read), writer (Optional[asyncio.StreamWriter], None until connected), logger (Logger).\n    def __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None  # super().__init__() with no logger, then its own logger\n    async def _exchange(self) -> int  # asyncio.open_connection(proxy_host, proxy_port), keeps self.writer, writes f\"CONNECT {host}:{port} HTTP/1.1\\r\\nHost: {host}:{port}\\r\\n\\r\\n\" in ascii, drains, reads one line (decoded ascii, errors=\"replace\"). Returns int(second token) when it is digits, else 0.\n    async def initialize(self) -> None  # sets status to 0 and logs DEBUG. Raises nothing.\n    async def run(self) -> None  # self.status = await asyncio.wait_for(self._exchange(), self.timeout_s). On (TimeoutError, OSError) it logs WARNING \"The probe of %s:%d failed: %s.\" (host, port, type(error).__name__) and leaves status 0. Otherwise it logs DEBUG \"The probe of %s:%d got %d.\". Raises nothing.\n    async def close(self) -> None  # closes self.writer when it is set and not already closing. Safe after a failed or partial initialize or run.\n\nModule `hscaffold.module.qa.runner.doctor.probe.factory.factory` (src/hscaffold/module/qa/runner/doctor/probe/factory/factory.py):\n\nclass ProxyProbeFactory(hscaffold.core.runnable.factory.factory.RunnableFactory[ProxyProbe]):\n    def __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None\n    Attributes: proxy_host, proxy_port, host, port, timeout_s, logger.\n    def create(self) -> ProxyProbe  # a new probe each call, built without passing a logger.",
    "done_when": "`uv run pytest tests/module/qa/runner/doctor/probe -n 2` passes, and `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/qa/runner/doctor/probe` and `uv run mypy src/hscaffold/module/qa/runner/doctor/probe` are clean.",
    "interface": "Module `hscaffold.module.qa.runner.doctor.probe.probe` (src/hscaffold/module/qa/runner/doctor/probe/probe.py):\n\nclass ProxyProbe(hscaffold.core.runnable.asynchronous.AsyncRunnable):\n    \"\"\"One CONNECT sent through the egress proxy, and the status it got.\"\"\"\n    Attributes: proxy_host (str), proxy_port (int), host (str), port (int), timeout_s (float), status (int, 0 until a status line is read), writer (Optional[asyncio.StreamWriter], None until connected), logger (Logger).\n    def __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None  # super().__init__() with no logger, then its own logger\n    async def _exchange(self) -> int  # asyncio.open_connection(proxy_host, proxy_port), keeps self.writer, writes f\"CONNECT {host}:{port} HTTP/1.1\\r\\nHost: {host}:{port}\\r\\n\\r\\n\" in ascii, drains, reads one line (decoded ascii, errors=\"replace\"). Returns int(second token) when it is digits, else 0.\n    async def initialize(self) -> None  # sets status to 0 and logs DEBUG. Raises nothing.\n    async def run(self) -> None  # self.status = await asyncio.wait_for(self._exchange(), self.timeout_s). On (TimeoutError, OSError) it logs WARNING \"The probe of %s:%d failed: %s.\" (host, port, type(error).__name__) and leaves status 0. Otherwise it logs DEBUG \"The probe of %s:%d got %d.\". Raises nothing.\n    async def close(self) -> None  # closes self.writer when it is set and not already closing. Safe after a failed or partial initialize or run.\n\nModule `hscaffold.module.qa.runner.doctor.probe.factory.factory` (src/hscaffold/module/qa/runner/doctor/probe/factory/factory.py):\n\nclass ProxyProbeFactory(hscaffold.core.runnable.factory.factory.RunnableFactory[ProxyProbe]):\n    def __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None\n    Attributes: proxy_host, proxy_port, host, port, timeout_s, logger.\n    def create(self) -> ProxyProbe  # a new probe each call, built without passing a logger.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "RegistryListing and RegistryListingFactory in core/packaging",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/core/packaging/__init__.py",
      "src/hscaffold/core/packaging/listing/__init__.py",
      "src/hscaffold/core/packaging/listing/listing.py",
      "src/hscaffold/core/packaging/listing/factory/__init__.py",
      "src/hscaffold/core/packaging/listing/factory/factory.py"
    ],
    "brief": "Create the AsyncRunnable that starts the registry listing of a tool environment with its stdout and stderr kept apart, and its factory. It goes in a new core feature `core/packaging/`, which mirrors the existing models of `model/core/packaging/freeze/listing/`. The runnable is needed because `FixedCommand` merges stderr into the output and has no timeout of its own, so it does not fit the listing. Specifications: criterion 11 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T06-03 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md), the repository layout (docs/specs/03-technical/repository-layout.md): core is the foundations, and core imports only core and model.\n\nModel it on src/hscaffold/engine/orchestrator/run/command/command.py (start, communicate, close kills) but keep the two pipes apart. Follow AGENT.md: Google docstrings with Notes (never a shell, outputs never logged, the caller bounds it with asyncio.wait_for), log ERROR before re-raising, loggers never passed. `__init__.py` files are empty.\n\nInterface (the tests and the code meet on it): Module `hscaffold.core.packaging.listing.listing` (src/hscaffold/core/packaging/listing/listing.py):\n\nclass RegistryListing(hscaffold.core.runnable.asynchronous.AsyncRunnable):\n    \"\"\"The child process that prints the registry listing of a tool environment, its two outputs kept apart.\"\"\"\n    Attributes: interpreter (Path), script (Path), arguments (List[str], [str(interpreter), str(script)]), output (str, the decoded stdout, \"\" until run), error_output (str, the decoded stderr, \"\" until run), exit_code (Optional[int], None until run), process (Optional[asyncio.subprocess.Process], None until run), logger (Logger).\n    def __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None  # super().__init__() with no logger, then its own logger\n    async def initialize(self) -> None  # logs DEBUG. Raises nothing.\n    async def run(self) -> None  # asyncio.create_subprocess_exec(*self.arguments, stdout=PIPE, stderr=PIPE), with the engine's environment and standard input inherited, never a shell. Then communicate(), decode both outputs as utf-8 with errors=\"replace\", and keep the exit code. A non-zero exit code raises nothing and logs WARNING. Raises OSError when the process cannot be started: it logs ERROR with the error's type name, then raises again unchanged.\n    async def close(self) -> None  # kills the process when it is still running (ProcessLookupError ignored), then awaits it. Safe before run().\n    Notes: the caller bounds it with asyncio.wait_for(listing.execute(), timeout_s). The outputs are never logged.\n\nModule `hscaffold.core.packaging.listing.factory.factory` (src/hscaffold/core/packaging/listing/factory/factory.py):\n\nclass RegistryListingFactory(hscaffold.core.runnable.factory.factory.RunnableFactory[RegistryListing]):\n    def __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None\n    Attributes: interpreter, script, logger.\n    def create(self) -> RegistryListing  # a new listing each call, built without passing a logger.",
    "done_when": "`uv run pytest tests/core/packaging -n 2` passes, and `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/core/packaging` and `uv run mypy src/hscaffold/core/packaging` are clean.",
    "interface": "Module `hscaffold.core.packaging.listing.listing` (src/hscaffold/core/packaging/listing/listing.py):\n\nclass RegistryListing(hscaffold.core.runnable.asynchronous.AsyncRunnable):\n    \"\"\"The child process that prints the registry listing of a tool environment, its two outputs kept apart.\"\"\"\n    Attributes: interpreter (Path), script (Path), arguments (List[str], [str(interpreter), str(script)]), output (str, the decoded stdout, \"\" until run), error_output (str, the decoded stderr, \"\" until run), exit_code (Optional[int], None until run), process (Optional[asyncio.subprocess.Process], None until run), logger (Logger).\n    def __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None  # super().__init__() with no logger, then its own logger\n    async def initialize(self) -> None  # logs DEBUG. Raises nothing.\n    async def run(self) -> None  # asyncio.create_subprocess_exec(*self.arguments, stdout=PIPE, stderr=PIPE), with the engine's environment and standard input inherited, never a shell. Then communicate(), decode both outputs as utf-8 with errors=\"replace\", and keep the exit code. A non-zero exit code raises nothing and logs WARNING. Raises OSError when the process cannot be started: it logs ERROR with the error's type name, then raises again unchanged.\n    async def close(self) -> None  # kills the process when it is still running (ProcessLookupError ignored), then awaits it. Safe before run().\n    Notes: the caller bounds it with asyncio.wait_for(listing.execute(), timeout_s). The outputs are never logged.\n\nModule `hscaffold.core.packaging.listing.factory.factory` (src/hscaffold/core/packaging/listing/factory/factory.py):\n\nclass RegistryListingFactory(hscaffold.core.runnable.factory.factory.RunnableFactory[RegistryListing]):\n    def __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None\n    Attributes: interpreter, script, logger.\n    def create(self) -> RegistryListing  # a new listing each call, built without passing a logger.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "PluginCheck runs its own check through FixedCommand",
    "agent": "implementer",
    "depends_on": [
      "K07"
    ],
    "files": [
      "packaging/marketplaces/check.py"
    ],
    "brief": "Replace the `subprocess.run` of `PluginCheck.own_check` with the engine's `FixedCommand`, built by `FixedCommandFactory`, bounded by `asyncio.wait_for` with `TIMEOUT_S`. FixedCommand's options fit this case: no shell, the program looked up on PATH, the environment inherited, the output merged and only logged, the exit code deciding, close killing a program that outlives the timeout. Specifications: criteria 5, 11 and 12 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T06-03 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nRun it in the working folder (`Path.cwd()`), so that a relative plugin folder means what it meant. Keep the lines `main()` prints, its exit codes and the log levels. Update the docstring of `own_check`, and add a class Notes bullet: the tool's check is a FixedCommand. Remove the `subprocess` import.\n\nInterface (the tests and the code meet on it): Script packaging/marketplaces/check.py, loaded by path. Class PluginCheck: its constants (TIMEOUT_S: ClassVar[int] = 120 included), __init__(tool: str, folder: Path, version: str, layout: ToolLayout, logger: Optional[Logger] = None), problems() -> List[str], passes() -> bool and the static main() -> int are unchanged.\n    def own_check(self) -> Optional[bool]  # command = self.layout.validator.split(), and program = shutil.which(command[0]). With no command or no program it returns None, as today. Otherwise it builds fixed = FixedCommandFactory([program, *command[1:], str(self.folder)], Path.cwd()).create() and runs asyncio.run(asyncio.wait_for(fixed.execute(), self.TIMEOUT_S)). On (SEFixedCommandUnstartable, TimeoutError) it logs WARNING \"The own check of %s did not finish: %s.\" and returns False. When fixed.result is None or result.exit_code != 0 it logs WARNING with the tool and result.output and returns False. Otherwise it logs INFO and returns True. It raises nothing.\n    check.py no longer imports subprocess.\n\nExisting engine classes it uses (unchanged): hscaffold.engine.orchestrator.run.command.factory.factory.FixedCommandFactory(argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None), whose create() -> FixedCommand. hscaffold.engine.orchestrator.run.command.command.FixedCommand(AsyncRunnable): execute() leaves result: Optional[FixedCommandResult] (argv, exit_code, output: stdout and stderr merged), and close() kills a running process. hscaffold.engine.orchestrator.run.command.exception.SEFixedCommandUnstartable is raised when the program cannot be found or started.",
    "done_when": "`uv run pytest tests/packaging/marketplace -n 2` passes, and `uv run ruff check packaging/marketplaces/check.py` and `uv run mypy packaging/marketplaces/check.py` are clean. `grep -n subprocess packaging/marketplaces/check.py` prints nothing.",
    "interface": "Script packaging/marketplaces/check.py, loaded by path. Class PluginCheck: its constants (TIMEOUT_S: ClassVar[int] = 120 included), __init__(tool: str, folder: Path, version: str, layout: ToolLayout, logger: Optional[Logger] = None), problems() -> List[str], passes() -> bool and the static main() -> int are unchanged.\n    def own_check(self) -> Optional[bool]  # command = self.layout.validator.split(), and program = shutil.which(command[0]). With no command or no program it returns None, as today. Otherwise it builds fixed = FixedCommandFactory([program, *command[1:], str(self.folder)], Path.cwd()).create() and runs asyncio.run(asyncio.wait_for(fixed.execute(), self.TIMEOUT_S)). On (SEFixedCommandUnstartable, TimeoutError) it logs WARNING \"The own check of %s did not finish: %s.\" and returns False. When fixed.result is None or result.exit_code != 0 it logs WARNING with the tool and result.output and returns False. Otherwise it logs INFO and returns True. It raises nothing.\n    check.py no longer imports subprocess.\n\nExisting engine classes it uses (unchanged): hscaffold.engine.orchestrator.run.command.factory.factory.FixedCommandFactory(argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None), whose create() -> FixedCommand. hscaffold.engine.orchestrator.run.command.command.FixedCommand(AsyncRunnable): execute() leaves result: Optional[FixedCommandResult] (argv, exit_code, output: stdout and stderr merged), and close() kills a running process. hscaffold.engine.orchestrator.run.command.exception.SEFixedCommandUnstartable is raised when the program cannot be found or started.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "Telemetry runs its worker instead of starting a thread",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/telemetry/telemetry.py"
    ],
    "brief": "Change `Telemetry` so that it builds the delivery's `TelemetryWorker` through `TelemetryWorkerFactory` and only runs it. Remove the `Thread(...)` start, the `asyncio.run` and the `_deliver` method from telemetry.py. Keep the `delivery` attribute, now the worker's thread, so that tests/module/telemetry/telemetry/test_guard.py (`telemetry.delivery.join(timeout=30.0)`) and tests/telemetry/ pass unchanged. Specifications: criteria 5, 9 and 12 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T01-08 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nUpdate the class docstring: add `worker` to Attributes, describe `delivery` as the worker's thread, and fit the Notes about the daemon thread to the worker. Every message, exit code and output stays as today: the broad excepts of `record_command` still catch any failure.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.telemetry.telemetry` (src/hscaffold/module/telemetry/telemetry.py), class Telemetry (public signatures unchanged: __init__(project=None, home=None, environment=None, console=None, version=None, logger=None), build_event, collector, is_active, record_command, guard, turn_on, turn_off):\n    New attribute worker (Optional[TelemetryWorker]): the worker that delivers this run's pending events, None when none started.\n    Attribute delivery (Optional[threading.Thread]) is kept: it is worker.thread once the worker ran, else None.\n    The private _deliver method is removed. _start_delivery(self, queue: TelemetryQueue, address: str, count: int) -> None builds TelemetryWorkerFactory(queue, address, event_count=count).create(), calls its execute(), then sets self.worker and self.delivery = worker.thread. telemetry.py no longer imports asyncio and no longer calls Thread(...) or TelemetryDeliveryFactory.\n\nModule `hscaffold.module.telemetry.worker.worker` (src/hscaffold/module/telemetry/worker/worker.py):\nclass TelemetryWorker(hscaffold.core.runnable.synchronous.Runnable):\n    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None\n    Attributes: queue, address, timeout_s, event_count, thread (Optional[threading.Thread], None until initialize()), logger.\n    def initialize(self) -> None  # builds the daemon Thread, not started\n    def run(self) -> None  # starts it, never waits\n    def close(self) -> None  # never joins\n\nModule `hscaffold.module.telemetry.worker.factory.factory` (src/hscaffold/module/telemetry/worker/factory/factory.py):\nclass TelemetryWorkerFactory(RunnableFactory[TelemetryWorker]):\n    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> TelemetryWorker",
    "done_when": "`uv run pytest tests/module/telemetry tests/telemetry -n 2` passes, and `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/telemetry` and `uv run mypy src/hscaffold/module/telemetry` are clean.",
    "interface": "Module `hscaffold.module.telemetry.telemetry` (src/hscaffold/module/telemetry/telemetry.py), class Telemetry (public signatures unchanged: __init__(project=None, home=None, environment=None, console=None, version=None, logger=None), build_event, collector, is_active, record_command, guard, turn_on, turn_off):\n    New attribute worker (Optional[TelemetryWorker]): the worker that delivers this run's pending events, None when none started.\n    Attribute delivery (Optional[threading.Thread]) is kept: it is worker.thread once the worker ran, else None.\n    The private _deliver method is removed. _start_delivery(self, queue: TelemetryQueue, address: str, count: int) -> None builds TelemetryWorkerFactory(queue, address, event_count=count).create(), calls its execute(), then sets self.worker and self.delivery = worker.thread. telemetry.py no longer imports asyncio and no longer calls Thread(...) or TelemetryDeliveryFactory.\n\nModule `hscaffold.module.telemetry.worker.worker` (src/hscaffold/module/telemetry/worker/worker.py):\nclass TelemetryWorker(hscaffold.core.runnable.synchronous.Runnable):\n    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None\n    Attributes: queue, address, timeout_s, event_count, thread (Optional[threading.Thread], None until initialize()), logger.\n    def initialize(self) -> None  # builds the daemon Thread, not started\n    def run(self) -> None  # starts it, never waits\n    def close(self) -> None  # never joins\n\nModule `hscaffold.module.telemetry.worker.factory.factory` (src/hscaffold/module/telemetry/worker/factory/factory.py):\nclass TelemetryWorkerFactory(RunnableFactory[TelemetryWorker]):\n    def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, event_count: Optional[int] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> TelemetryWorker",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "QaDoctor only runs the proxy probe",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/qa/runner/doctor/doctor.py"
    ],
    "brief": "Change `QaDoctor` so that its `_probe` builds a `ProxyProbe` through `ProxyProbeFactory`, runs it and returns its status. Remove `_exchange` and the `asyncio` import, so that doctor.py opens no connection itself. Specifications: criteria 5, 10 and 12 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nThe console lines, the exit codes and the `doctor()` flow stay exactly as today. Update the docstring of `_probe` (Returns: the probe's status, 0 when nothing usable came back in time) and add a Notes bullet to the class: the CONNECT is sent by `ProxyProbe`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.qa.runner.doctor.doctor` (src/hscaffold/module/qa/runner/doctor/doctor.py), class QaDoctor. Its constructor and doctor() are unchanged: __init__(project: Path, allowlist: Optional[Path] = None, settings: Optional[RunnerSettings] = None, console: Optional[TerminalConsole] = None, search_path: Optional[str] = None, runtime: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) and async doctor() -> ExitCode.\n    The private _exchange method is removed.\n    async def _probe(self, proxy: EgressProxy, host: str, port: int) -> int  # probe = ProxyProbeFactory(proxy.host, proxy.port, host, port, self.settings.probe_timeout_s).create(), await probe.execute(), returns probe.status (0 when nothing usable came back in time). Raises nothing.\n    doctor.py no longer imports asyncio.\n\nModule `hscaffold.module.qa.runner.doctor.probe.probe`: class ProxyProbe(AsyncRunnable) with __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None, attribute status (int, 0 until a status line is read), async initialize/run/close. It raises nothing for a refused, silent or timed-out proxy.\nModule `hscaffold.module.qa.runner.doctor.probe.factory.factory`: class ProxyProbeFactory(RunnableFactory[ProxyProbe]) with __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None and create(self) -> ProxyProbe.",
    "done_when": "`uv run pytest tests/module/qa/runner/doctor tests/e2e/qa/runner/doctor -n 2` passes, and `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/qa/runner/doctor` and `uv run mypy src/hscaffold/module/qa/runner/doctor` are clean.",
    "interface": "Module `hscaffold.module.qa.runner.doctor.doctor` (src/hscaffold/module/qa/runner/doctor/doctor.py), class QaDoctor. Its constructor and doctor() are unchanged: __init__(project: Path, allowlist: Optional[Path] = None, settings: Optional[RunnerSettings] = None, console: Optional[TerminalConsole] = None, search_path: Optional[str] = None, runtime: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) and async doctor() -> ExitCode.\n    The private _exchange method is removed.\n    async def _probe(self, proxy: EgressProxy, host: str, port: int) -> int  # probe = ProxyProbeFactory(proxy.host, proxy.port, host, port, self.settings.probe_timeout_s).create(), await probe.execute(), returns probe.status (0 when nothing usable came back in time). Raises nothing.\n    doctor.py no longer imports asyncio.\n\nModule `hscaffold.module.qa.runner.doctor.probe.probe`: class ProxyProbe(AsyncRunnable) with __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None, attribute status (int, 0 until a status line is read), async initialize/run/close. It raises nothing for a refused, silent or timed-out proxy.\nModule `hscaffold.module.qa.runner.doctor.probe.factory.factory`: class ProxyProbeFactory(RunnableFactory[ProxyProbe]) with __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger] = None) -> None and create(self) -> ProxyProbe.",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "ToolEnvironment runs its listing through RegistryListing",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K12"
    ],
    "files": [
      "packaging/pypi/environment.py"
    ],
    "brief": "Replace the `subprocess.run` of `ToolEnvironment.listing` with a `RegistryListing` built by `RegistryListingFactory`, bounded by `asyncio.wait_for` with `TIMEOUT_S`. Keep every outward behaviour: the JSON is read from stdout only, a non-zero exit raises `subprocess.CalledProcessError` after the same ERROR log, and `main()` keeps its output and exit codes. Specifications: criteria 5, 11 and 12 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T06-03 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nThe file stays a script loaded by path that imports `hscaffold` absolutely. Update the docstrings: Raises of `listing` (CalledProcessError, TimeoutError, FileNotFoundError), and a class Notes bullet saying the program is started by `RegistryListing` and why FixedCommand does not fit (stderr merged into the output).\n\nInterface (the tests and the code meet on it): Script packaging/pypi/environment.py, loaded by path. Class ToolEnvironment: KIND, LISTING, TIMEOUT_S (ClassVar[float] = 120.0), __init__(folder: Path, logger: Optional[Logger] = None), interpreter() -> Path (raises FileNotFoundError), lists(name: str, kind: Optional[str] = None) -> bool and the static main() -> int are all unchanged.\n    def listing(self) -> List[KindListing]  # builds RegistryListingFactory(self.interpreter(), self.LISTING).create() and runs asyncio.run(asyncio.wait_for(listing.execute(), self.TIMEOUT_S)). On a non-zero exit_code it logs ERROR \"The listing exited with code %d.\" and raises subprocess.CalledProcessError(exit_code, listing.arguments, output=listing.output, stderr=listing.error_output). On TimeoutError it logs ERROR and raises again. It parses only listing.output as JSON, into KindListing sorted by kind. Raises: subprocess.CalledProcessError, TimeoutError, FileNotFoundError.\n    environment.py no longer calls subprocess.run. It imports subprocess only for CalledProcessError.\n\nModule `hscaffold.core.packaging.listing.listing`: class RegistryListing(AsyncRunnable) with __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None. Attributes: arguments (List[str]), output (str, stdout), error_output (str, stderr), exit_code (Optional[int]), process. initialize/run/close are async. A non-zero exit raises nothing, and close kills a running process.\nModule `hscaffold.core.packaging.listing.factory.factory`: class RegistryListingFactory(RunnableFactory[RegistryListing]) with __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None and create(self) -> RegistryListing.",
    "done_when": "`uv run pytest tests/packaging/pypi -n 2` passes, and `uv run ruff check packaging/pypi/environment.py` and `uv run mypy packaging/pypi/environment.py` are clean. `grep -n 'subprocess.run' packaging/pypi/environment.py` prints nothing.",
    "interface": "Script packaging/pypi/environment.py, loaded by path. Class ToolEnvironment: KIND, LISTING, TIMEOUT_S (ClassVar[float] = 120.0), __init__(folder: Path, logger: Optional[Logger] = None), interpreter() -> Path (raises FileNotFoundError), lists(name: str, kind: Optional[str] = None) -> bool and the static main() -> int are all unchanged.\n    def listing(self) -> List[KindListing]  # builds RegistryListingFactory(self.interpreter(), self.LISTING).create() and runs asyncio.run(asyncio.wait_for(listing.execute(), self.TIMEOUT_S)). On a non-zero exit_code it logs ERROR \"The listing exited with code %d.\" and raises subprocess.CalledProcessError(exit_code, listing.arguments, output=listing.output, stderr=listing.error_output). On TimeoutError it logs ERROR and raises again. It parses only listing.output as JSON, into KindListing sorted by kind. Raises: subprocess.CalledProcessError, TimeoutError, FileNotFoundError.\n    environment.py no longer calls subprocess.run. It imports subprocess only for CalledProcessError.\n\nModule `hscaffold.core.packaging.listing.listing`: class RegistryListing(AsyncRunnable) with __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None. Attributes: arguments (List[str]), output (str, stdout), error_output (str, stderr), exit_code (Optional[int]), process. initialize/run/close are async. A non-zero exit raises nothing, and close kills a running process.\nModule `hscaffold.core.packaging.listing.factory.factory`: class RegistryListingFactory(RunnableFactory[RegistryListing]) with __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None and create(self) -> RegistryListing.",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "README of the new core/packaging feature, and its row in core/README.md",
    "agent": "doc-writer",
    "depends_on": [
      "K12"
    ],
    "files": [
      "src/hscaffold/core/packaging/README.md",
      "src/hscaffold/core/README.md"
    ],
    "brief": "Write src/hscaffold/core/packaging/README.md for the new core feature. Give it the shape of the readme skill (.claude/skills/readme/) and of a sibling such as src/hscaffold/core/runnable/README.md: header, status, table of contents, overview, how it works with a Mermaid diagram of `RegistryListingFactory` → `RegistryListing` (initialize, run with stdout and stderr apart, close killing a running child) as used by `packaging/pypi/environment.py`, the structure, usage, testing (`uv run pytest tests/core/packaging -n 2`) and related documentation. Its code-graph section reads `> No code graph: <why>` (graphs are drawn per phase, TKT-29). Then add the `packaging/` row to src/hscaffold/core/README.md wherever it lists the core features. Specifications to link: criterion 11 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), REQ-T06-03 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), and the repository layout (docs/specs/03-technical/repository-layout.md). British English, no `.graphify/`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/packaging` prints nothing, and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "README of module/telemetry: the worker",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/telemetry/README.md"
    ],
    "brief": "Update src/hscaffold/module/telemetry/README.md for the new `worker/` folder. In How it works, the daemon thread is now owned by `TelemetryWorker`, built by `TelemetryWorkerFactory`, the only class of the engine that starts a thread (criterion 9 of REQ-T01-10, docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md). Update the Mermaid diagram node of the thread, step 4, the Structure tree (`worker/` and `worker/factory/`) and the Delivers table (a REQ-T01-10 row). Keep REQ-T01-08 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) as the source of the behaviour. Keep the readme skill's shape (.claude/skills/readme/) and British English. Leave the graph section's image and counts as they are: no `.graphify/` is drawn or changed (TKT-29).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/telemetry` prints nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K16",
    "title": "README of module/qa: the doctor's proxy probe",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/qa/README.md"
    ],
    "brief": "Update src/hscaffold/module/qa/README.md where it describes the QA doctor and the runner's folders. The doctor's `CONNECT` through the egress proxy is now sent by `ProxyProbe`, an AsyncRunnable in `runner/doctor/probe/` built by `ProxyProbeFactory`, and `QaDoctor` only runs it (criterion 10 of REQ-T01-10, docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md, and D59, docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md). Add it to the Structure tree and to the prose or diagram of how the doctor works. Keep the readme skill's shape (.claude/skills/readme/) and British English. Do not touch any `.graphify/` (TKT-29).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/qa` prints nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K18",
    "title": "READMEs of packaging and packaging/marketplaces: the runnables of the checks",
    "agent": "doc-writer",
    "depends_on": [
      "K13",
      "K14"
    ],
    "files": [
      "packaging/README.md",
      "packaging/marketplaces/README.md"
    ],
    "brief": "Update packaging/marketplaces/README.md where it describes `check.py`: the tool's own plugin check now runs as the engine's `FixedCommand` (built by `FixedCommandFactory`, bounded by its 120 s timeout, its exit code deciding). Update packaging/README.md where it describes `pypi/environment.py`: the registry listing of the installed tool now runs as `RegistryListing` of `hscaffold.core.packaging.listing`, built by its factory, its stdout read as JSON and its stderr kept apart. Specifications to link: criterion 11 of REQ-T01-10 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) and REQ-T06-03 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md). The commands, outputs and exit codes are unchanged (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Keep the readme skill's shape and British English, and do not touch any `.graphify/` (TKT-29).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder packaging/marketplaces` prints nothing, and `python3 .claude/scripts/docs/readmes.py check --folder packaging` prints nothing.",
    "interface": "",
    "wave": 4
  }
]
```

</details>
