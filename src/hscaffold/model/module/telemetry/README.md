<p align="center">
  <h1 align="center">📡 <code>model/module/telemetry/</code></h1>
</p>

<p align="center">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The telemetry models</b> define <b>the one event</b> that telemetry may send, <b>the record</b> kept on the machine,
  and <b>the enums</b> they use. They are <b>strict</b>: an event with any other field, or a value that could be a path,
  a sentence or a name, is refused, and no message quotes the refused value.
</p>

> [!NOTE]
> **Status: built by ticket T9.14, in phase [P9](../../../../../docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md).**
> The models are complete for the four fields of [REQ-T01-08](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md).
> The field list, its values and the telemetry key of `harness.yaml` are Proposed in the specifications, and are to be
> confirmed by the owner ([Q5](../../../../../docs/specs/07-questions/q5-telemetry.md)).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`model/module/telemetry/` is the models part of the [telemetry module](../../../module/telemetry/README.md). It sits in
the `model/` layer, the bottom of the [layers of the engine](../../README.md) (D54): it imports only
`hscaffold.model` and `hscaffold.core.exception`, and it never logs. The module above it reads and writes these models
and raises their exceptions.

| Delivers | Specification |
| --- | --- |
| The one event telemetry sends: a command, its outcome, the version and the system family | [REQ-T01-08](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), criterion 3 (Proposed) |
| The record kept on the machine: the consent and the events not sent yet | [REQ-T01-08](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), criteria 1 and 7 |
| No personal data, and no field outside the list | [NFR-PRIV-04](../../../../../docs/specs/05-non-functional/privacy.md) |

## 💼 Business logic

- **One event, four fields** ([REQ-T01-08](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md),
  criterion 4). The event is the privacy boundary of the telemetry: it holds the command, the outcome, the version and
  the system family, and nothing else.
- **The command is a short name** of up to 32 lower-case letters, digits and hyphens, so no path or argument can pass.
- **The version is a version number**, of 1 to 64 letters, digits, dots, plus signs, exclamation marks or hyphens.
- **Outcomes are three classes:** `ok`, `refused` and `failed` (Proposed in REQ-T01-08).
- **Consent is an answer, not a default:** granted, refused, or nothing yet, which is `None` until the person answers.
- **A record keeps at most 500 events**, in the order they happened, so a machine that never reaches a collector does
  not fill up.

## ⚙️ How it works

```mermaid
classDiagram
    class CommandOutcome {
        <<enum>>
        ok
        refused
        failed
    }
    class SystemFamily {
        <<enum>>
        linux
        macos
        windows
        other
    }
    class TelemetryConsent {
        <<enum>>
        granted
        refused
    }
    class TelemetryEvent {
        command str
        outcome CommandOutcome
        version str
        system SystemFamily
    }
    class TelemetryRecord {
        consent TelemetryConsent
        events List~TelemetryEvent~
    }
    TelemetryEvent --> CommandOutcome
    TelemetryEvent --> SystemFamily
    TelemetryRecord --> TelemetryConsent
    TelemetryRecord --> TelemetryEvent
```

1. **Enums.** [`enums.py`](enums.py) holds the three `StrEnum`s, each `@unique`, sorted by name: `CommandOutcome`,
   `SystemFamily` and `TelemetryConsent`.
2. **The event.** [`TelemetryEvent`](event/event.py) is frozen and forbids extra fields. Each field has a
   `field_validator` in `mode="before"`: the command must match `COMMAND_PATTERN`, the version must match
   `VERSION_PATTERN`, and the outcome and the system family must be a member of their enum or its exact value. Anything
   else raises its own exception from [`event/exception/`](event/exception/telemetry_event_exceptions.py).
3. **The record.** [`TelemetryRecord`](record/record.py) is frozen and forbids extra fields. Its `consent` is `None`
   until the person answers. Its `events` is a list of `TelemetryEvent`, and a `None` becomes an empty list. A value that
   is not a list, or a consent that is not a member of `TelemetryConsent`, raises its exception from
   [`record/exception/`](record/exception/telemetry_record_exceptions.py).
4. **Exceptions.** Every error of this folder is an `SEInvalidTelemetry...Exception`, a subclass of
   `SEInvalidModelException`, and each field has its own `SETelemetry...Invalid...` class. A message says what is wrong
   and what is expected, and it never quotes the refused value (the rule of [`event.py`](event/event.py)).

## 🕸️ Code graph

![graphify graph of model/module/telemetry](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `TelemetryEvent` (11 edges),
`SEInvalidTelemetryEventException` (7), `TelemetryRecord` (7), `CommandOutcome` (6), `SystemFamily` (6) and
`TelemetryConsent` (6).

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/telemetry
```

## 📁 Structure

```text
telemetry/
├── __init__.py
├── enums.py                # CommandOutcome, SystemFamily, TelemetryConsent
├── event/
│   ├── event.py            # TelemetryEvent: the one event telemetry sends
│   └── exception/          # SEInvalidTelemetryEventException and its four field errors
└── record/
    ├── record.py           # TelemetryRecord: the consent and the events kept on the machine
    └── exception/          # SEInvalidTelemetryRecordException and its two errors
```

## 📖 Related documentation

- [REQ-T01-08 Telemetry, opt-in and off by default](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md)
- [D50 Telemetry, opt-in and off by default](../../../../../docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md)
- [NFR-PRIV-01 to NFR-PRIV-07, privacy](../../../../../docs/specs/05-non-functional/privacy.md)
- [The telemetry module, which reads and writes these models](../../../module/telemetry/README.md)

<p align="center"><sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, the generic ticket engine · Apache-2.0</sub></p>
