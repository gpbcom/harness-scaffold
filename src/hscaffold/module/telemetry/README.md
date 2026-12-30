<p align="center">
  <h1 align="center">📡 <code>telemetry/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The telemetry module</b> counts <b>which command ran and how it ended</b>, and only when the person has
  <b>turned it on</b> and <b>agreed on this machine</b>. It sends <b>four fields</b>, never code, a path, a name or
  any content, and it never makes a command wait, fail or change its exit code.
</p>

> [!NOTE]
> **Status: built, its command wiring and its collector to come, in phase [P9](../../../../docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md).**
> Ticket T9.14 built the consent, the queue, the delivery and the statement of this folder, and the event and record
> models of [`model/module/telemetry/`](../../model/module/telemetry/README.md). The engine ships no collector
> address, so nothing is sent until one is set in the environment. The status of each field of
> [REQ-T01-08](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md)
> marked Proposed is still to be confirmed by the owner.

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

`telemetry/` is one of the eight [modules](../README.md), the feature of the telemetry decision
[D50](../../../../docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md). It sits in the `module/`
layer: it may use [`core/`](../../core/README.md) and [`model/`](../../model/README.md), and only
[`command/`](../../command/README.md) calls it, through [`Telemetry`](telemetry.py).

| Delivers | Specification |
| --- | --- |
| Telemetry off by default, turned on only after the person has seen what is sent | [REQ-T01-08](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) |
| The statement of the fields, and the one-question consent | [REQ-T01-08](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), criterion 2 |
| The `telemetry` key of `harness.yaml` (Proposed) | [I-T01-02](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md) |
| The privacy rules: no telemetry call, nothing personal, nothing uploaded unredacted | [NFR-PRIV-01](../../../../docs/specs/05-non-functional/privacy.md) and [NFR-PRIV-04](../../../../docs/specs/05-non-functional/privacy.md) |
| The one thread of the engine, owned by a runnable built by its factory (Proposed: `TelemetryWorker`) | [REQ-T01-10](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), criterion 9 |

## 💼 Business logic

- **Off unless the person turns it on** ([D50](../../../../docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md),
  [REQ-T01-08](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md)).
  A project sends nothing unless its `harness.yaml` turns the `telemetry` key on **and** the person agreed on this
  machine. A project that sets none of the keys behaves as today ([D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- **The person sees before they agree.** The consent flow prints every field, an example event and the collector
  address, then asks a question that defaults to no. Nothing is written before a yes.
- **Only four fields leave the machine** ([REQ-T01-08](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md),
  criterion 3): the command, its outcome, the engine's version and the family of operating system. The event model
  refuses any value that could be a path, a sentence or a name (see the [model](../../model/module/telemetry/README.md)).
- **Never sent:** code, paths, names of the project or of a person, file contents, and error text.
- **Telemetry never changes a command.** A failure of telemetry is logged at `INFO` by its type name, and never reaches
  the output or the exit code ([NFR-PRIV-01](../../../../docs/specs/05-non-functional/privacy.md)).
- **Switch off, no trace.** Turning it off, or setting the switch to off, stops every event and deletes the queued ones.

## ⚙️ How it works

```mermaid
flowchart TD
    cmd[Command runs] --> begin[Telemetry.guard: before]
    begin --> key{harness.yaml<br/>telemetry on?}
    key -- no --> rm[Remove the record]
    key -- yes --> sw{HSCAFFOLD_TELEMETRY<br/>off?}
    sw -- yes --> clr[Clear the queued events]
    sw -- no --> addr{HSCAFFOLD_TELEMETRY_COLLECTOR<br/>set to http or https?}
    addr -- no --> run[Run the command]
    addr -- yes --> consent{Consent granted<br/>on this machine?}
    consent -- no --> run
    consent -- yes --> queued{Events queued?}
    queued -- yes --> thread[[Daemon thread of TelemetryWorker: POST the events]]
    queued -- no --> run
    thread --> run
    run --> end_[Telemetry: after]
    end_ --> add[Queue the event of this command]
    add --> collector[(Collector)]
    thread -.->|POST JSON, 5 s timeout| collector
```

The diagram reads from the top. The queued event is the one of the command that just ran, and it is sent by the next
command, in a thread that nobody waits for.

1. **Decide before the command.** [`Telemetry`](telemetry.py) reads `harness.yaml` through `HarnessConfigFile`.
   Without the key, the record is removed. With the switch `HSCAFFOLD_TELEMETRY` set to `0`, `false`, `no` or `off`
   (in any case), the queued events are cleared and the consent is kept.
2. **Find the collector.** `HSCAFFOLD_TELEMETRY_COLLECTOR` must be an `http` or `https` address with a host. The engine
   ships no address, so with none set nothing is sent or queued.
3. **Ask once, on a terminal.** When the key is on, the command is named and no consent is recorded yet, the flow in
   [`consent/consent.py`](consent/consent.py) prints the statement and asks. A yes stores `granted` through
   [`queue/queue.py`](queue/queue.py); a no, or no terminal, stores nothing.
4. **Start the delivery.** When telemetry is active and events are queued, [`TelemetryWorkerFactory`](worker/factory/factory.py)
   builds a [`TelemetryWorker`](worker/worker.py), the one runnable of the engine that starts a thread (criterion 9 of
   [REQ-T01-10](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md)).
   The worker's daemon thread, never joined, runs [`TelemetryDelivery`](delivery/delivery.py). It takes a lock, posts
   the events queued before the command began (counted then, so that the command's own event waits for the next run)
   as JSON with a `User-Agent` that names no Python version, and drops them only on a 2xx answer.
5. **Run the command.** The command itself is never delayed by the delivery.
6. **Queue the event after.** The outcome is `ok` for exit code 0, `refused` for 2 and 130 (the interrupt), and
   `failed` for any other code. [`queue/queue.py`](queue/queue.py) adds the event to the record, which keeps at most
   500 events, oldest first, and does nothing when the record cannot be locked.

### Where the consent and the queue are kept

The record of a project is `record.json` in `~/.hscaffold/telemetry/<digest>/`, where `<digest>` is a short digest of
the project's resolved path, written nowhere. It holds the consent and the events. Its lock files, `record.lock` and
`delivery.lock`, sit beside it. Nothing is written to the project folder, and no file is written until the person says
yes.

| Event | What is deleted |
| --- | --- |
| The key `telemetry` is off in `harness.yaml` | The whole record, consent included |
| The switch `HSCAFFOLD_TELEMETRY` is off | The queued events, the consent is kept |
| The person turns telemetry off | The whole record |
| The collector answers 2xx | The events that were sent |

### The fields of an event

Each field is read from [`TelemetryEvent`](../../model/module/telemetry/event/event.py) by the statement, so the text
the person sees is the model's own.

| Field | Holds |
| --- | --- |
| `command` | The name of the command, in lower case, such as `init` |
| `outcome` | `ok`, `refused` or `failed` |
| `version` | The engine's version, such as `0.1.0` |
| `system` | `linux`, `macos`, `windows` or `other` |

### Why the fields are checked twice

The statement reads the fields of the model, and the model forbids extra ones, so the list shown is the list sent.

## 🕸️ Code graph

![graphify graph of telemetry](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `Telemetry` (26 edges),
`TelemetryQueue` (24), `TelemetryConsentFlow` (13), `TelemetryDelivery` (10) and `TelemetryDeliveryFactory` (8).

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/telemetry
```

## 📁 Structure

```text
telemetry/
├── telemetry.py            # Telemetry: decides, builds the event, queues it, starts the worker
├── consent/                # TelemetryConsentFlow: the statement, the question, turning on and off
├── delivery/               # TelemetryDelivery, the POST of the queued events, a runnable of the engine
│   └── factory/            # TelemetryDeliveryFactory, which builds a delivery
├── exception/              # SETelemetryError and its family, raised by the flows
├── queue/                  # TelemetryQueue: the record, its lock and its events on this machine
├── statement/              # TelemetryStatement: the text that says what is sent
└── worker/                 # TelemetryWorker, the one runnable that owns the daemon thread
    └── factory/            # TelemetryWorkerFactory, which builds the worker
```

## 🚀 Usage

The command layer uses the module through its `Telemetry` class, which the commands are to call (the wiring is still to come):

```python
telemetry = Telemetry()
telemetry.record_command("init")
telemetry.guard(report, application, "hscaffold")
```

`record_command` names the command and may ask the consent. `guard` runs the application between the telemetry steps,
whatever happens, and queues the event of the command after it. Both never raise a telemetry failure.

Operators set two environment variables:

| Variable | Does |
| --- | --- |
| `HSCAFFOLD_TELEMETRY` | `0`, `false`, `no` or `off` (any case) turns telemetry off for every run, whatever `harness.yaml` says |
| `HSCAFFOLD_TELEMETRY_COLLECTOR` | The `http` or `https` address of the collector. Unset, nothing is sent or queued |

The engine ships no collector address, so the module sends nothing until a team sets one of its own.

## ✅ Testing

The tests run each path with a local collector as a stand-in, in `tests/telemetry/`, as the REQ-T01-08 tests describe:

```bash
uv run pytest tests/telemetry -n 2
```

## 📖 Related documentation

- [REQ-T01-10 Every class that does network input and output, or starts a thread or a process, is a runnable](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md)
- [REQ-T01-08 Telemetry, opt-in and off by default](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md)
- [D50 Telemetry, opt-in and off by default](../../../../docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md) and [Q5](../../../../docs/specs/07-questions/q5-telemetry.md)
- [NFR-PRIV-01 to NFR-PRIV-07, privacy](../../../../docs/specs/05-non-functional/privacy.md)
- [I-T01-02 The harness.yaml schema](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)
- [The telemetry models](../../model/module/telemetry/README.md)

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic ticket engine · Apache-2.0</sub></p>
