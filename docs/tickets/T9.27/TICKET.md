# 🎫 T9.27: The other runnables: telemetry, the QA proxy probe and the packaging commands

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.27](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S27](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27), no fixed dates (sprints are ordering groups): One path for one-off agent calls, the HTTP exchange on httpx, the other runnables, among the other tickets of the sprint
- **Epic:** [E9.4 Agent calls and runnables](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): one engine path for every one-off agent call, the `ParamSpec` decorators of errors and retries, and every class that runs something a runnable

## 🔭 What it delivers

- The telemetry worker: one runnable, built by its factory, that owns the one daemon thread that runs the delivery of the events, in `src/hscaffold/module/telemetry/`, as [REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) criterion 9 states.
- The probe of the egress proxy as a runnable, built by its factory, which the QA doctor only runs, in `src/hscaffold/module/qa/runner/doctor/`, as [REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) criterion 10 states.
- The programs run by the tool environment (`packaging/pypi/environment.py`) and the marketplace check (`packaging/marketplaces/check.py`), started by a runnable built by its factory, as [REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) criterion 11 states.

## 📚 Features, use cases and business rules

- [📌 REQ-T01-10: Every class that does network input and output, or starts a thread or a process, is a runnable, in `src/` and `packaging/`](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md): "one runnable (Proposed: `TelemetryWorker`), built by its factory, owns the one daemon thread that runs `TelemetryDelivery`"; the ticket delivers its criteria 9 to 11.
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): "the probe of the QA doctor and the listing of the tool environment become runnables", and "telemetry's thread stays, owned by one named runnable".
- [📜 D36: The source project's runnables, generic base classes and boxed banners in the engine](../../specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md): a class that runs something has the lifecycle of a runnable, initialised, run and closed the same way.
- [📌 REQ-T01-08: Telemetry, opt-in and off by default](../../specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md): with the collector unreachable or slow, "the command's duration, output and exit code are unchanged".
- [📌 REQ-T06-03: Fixed commands run by the engine, their exit code deciding](../../specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md): the `FixedCommand` that criterion 11 of REQ-T01-10 proposes for the commands of the packaging checks, "where its options fit".
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project that sets nothing sees today's output, messages and exit codes.

## 🏗️ Technical pages it builds on

- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): `core/runnable/` holds "Runnable, AsyncRunnable and the generic RunnableFactory", and `tests/` has the same folders as the code.
- [🏗️ Architecture](../../technical/architecture.md#managed-files-and-the-orchestrator): a runnable of `core/runnable/` "acquires what it needs, does its work and releases everything, and a runnable is built only through its factory".

## 🖥️ Screens touched

- ➖ No screen: the ticket moves classes of the engine and of the packaging checks onto runnables, and changes no front end.

## 📊 Budgets touched

- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure): tests that passed before a V2 ticket and fail after it: 0.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests run on the three systems of the CI matrix (Windows, macOS, Linux).

## ☑️ Acceptance criteria

1. **Given** telemetry, **when** a command ends, **then** the delivery of its events does not hold it: one runnable, built by its factory, owns the one daemon thread that runs `TelemetryDelivery`. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md))
2. **Given** telemetry on and a collector that is unreachable or slow, **when** an event is sent, **then** the command's duration, output and exit code are unchanged. ([📌 REQ-T01-08](../../specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md))
3. **Given** the QA doctor, **when** it checks that the egress proxy lets a host through, **then** the `CONNECT` is sent by an `AsyncRunnable` built by its factory, and `QaDoctor` only runs it. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [📜 D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md))
4. **Given** `ToolEnvironment` and `PluginCheck` of `packaging/`, **when** they run a program, **then** it is started by a runnable built by its factory: the `FixedCommand` where its options fit, else a runnable of their own. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [📌 REQ-T06-03](../../specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md))
5. **Given** `src/hscaffold/module/telemetry/`, `src/hscaffold/module/qa/runner/doctor/`, `packaging/pypi/environment.py` and `packaging/marketplaces/check.py`, **when** they are read, **then** no thread and no `subprocess.run` is left there but the telemetry worker's thread. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [📜 D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md))
6. **Given** a project that sets nothing, **when** any command runs, **then** its output, its messages and its exit codes are as today, and the tests of the four areas and every existing test pass. ([📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- The convention rules that hold criteria 1 to 3 of REQ-T01-10, with their broken fixtures and their rows of `AGENT.md`, see [T9.28](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s33).
- `HttpExchange` and the classes moved onto it, see [T9.24](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).
- The Git host adapters as coroutines, see [T9.25](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- The project-management adapters as coroutines, see [T9.26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s32).

## 🧐 Assumptions

- REQ-T01-10 is "proposed, waiting for the owner's confirmation of its (Proposed) items": the names `TelemetryWorker` and `ProxyProbe`, and the `FixedCommand` for the packaging commands, are taken as written there.
- The roadmap row gives criteria 9 to 11. Criterion 12 of REQ-T01-10 (today's behaviour kept) is taken as a constraint on them.
- `TelemetryDelivery` calls `urlopen` itself. The specifications do not say this ticket moves it onto `HttpExchange`, and the row does not name it: the ticket leaves how it sends unchanged.
- The specifications do not say whether `FixedCommand` fits the two packaging commands: the plan reads its options and uses a runnable of their own where they do not fit.
- T9.34 and T9.36 work in areas near this ticket's (`module/qa/`, `packaging/marketplaces/`): the start rule decides what runs at once.
