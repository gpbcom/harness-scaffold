# 🎫 T9.14: Telemetry, opt-in and off by default

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Telemetry is off unless the optional `telemetry: true` key is in `harness.yaml` and the person has also agreed on their own machine. With no key, nothing is queued, sent or written.
- `hscaffold telemetry on` prints every field of the event with an example, then asks for a confirmation that defaults to no. `hscaffold telemetry off` writes the key as false and deletes the queue.
- An event holds four fields only: the command name, the outcome class, the engine's version and the system family.
- A command queues its event when it ends. The next command delivers the queue from a daemon thread that nobody waits for, so a slow or unreachable collector changes neither the output nor the exit code.
- `HSCAFFOLD_TELEMETRY=off`, a `CI` run or an input that is no terminal turns everything off.

## 🏗️ How it works

1. **The entry point:** `HscaffoldCommand` builds one shared `Telemetry`, in [`src/hscaffold/command/hscaffold.py:67`](../../../src/hscaffold/command/hscaffold.py#L67), and `main` runs every command through `Telemetry.guard` around `ErrorReport.guard`, in [`src/hscaffold/command/hscaffold.py:144`](../../../src/hscaffold/command/hscaffold.py#L144).
2. **Before the command:** `guard` calls `_begin`, in [`src/hscaffold/module/telemetry/telemetry.py:243`](../../../src/hscaffold/module/telemetry/telemetry.py#L243). With the key not on it removes the record, with the switch off it clears the queued events, and otherwise it keeps the delivery pending until the command is named.
3. **The key is read quietly:** `is_telemetry_on` never raises and logs only at DEBUG, so a missing or broken `harness.yaml` changes no output, in [`src/hscaffold/core/config/file.py:332`](../../../src/hscaffold/core/config/file.py#L332). The model field and its validator are in [`src/hscaffold/model/core/config/harness/config/config.py:143`](../../../src/hscaffold/model/core/config/harness/config/config.py#L143).
4. **The command is named:** the root callback gives `ctx.invoked_subcommand`, a registered name and never the person's text, to `record_command`, in [`src/hscaffold/command/hscaffold.py:86`](../../../src/hscaffold/command/hscaffold.py#L86). `record_command` may ask for the consent of a key put on by hand, then starts the delivery thread, in [`src/hscaffold/module/telemetry/telemetry.py:337`](../../../src/hscaffold/module/telemetry/telemetry.py#L337).
5. **The delivery:** one POST of `{"events": [...]}` with a neutral User-Agent and a 5 s timeout. A 2xx answer drops exactly the events sent, and any failure is logged at INFO by its type only, in [`src/hscaffold/module/telemetry/delivery/delivery.py:77`](../../../src/hscaffold/module/telemetry/delivery/delivery.py#L77).
6. **After the command:** `_end` builds the event from the exit code (0 `ok`, 2 and 130 `refused`, else `failed`) and queues it, in [`src/hscaffold/module/telemetry/telemetry.py:269`](../../../src/hscaffold/module/telemetry/telemetry.py#L269). The event is the privacy boundary: four fields and patterns that refuse paths, spaces and names, in [`src/hscaffold/model/module/telemetry/event/event.py:20`](../../../src/hscaffold/model/module/telemetry/event/event.py#L20).
7. **The queue:** one record per project and machine, in a folder named by a digest of the project path, with a lock tried a few times without waiting, in [`src/hscaffold/module/telemetry/queue/queue.py:72`](../../../src/hscaffold/module/telemetry/queue/queue.py#L72) and at most 500 events ([`src/hscaffold/module/telemetry/queue/queue.py:51`](../../../src/hscaffold/module/telemetry/queue/queue.py#L51)).
8. **Turning on and off:** `telemetry on` and `off` are a Typer group that only delegates, in [`src/hscaffold/command/telemetry/telemetry.py:50`](../../../src/hscaffold/command/telemetry/telemetry.py#L50). `turn_on` checks the project and the terminal, prints the statement, asks, then writes the key and records the consent, in [`src/hscaffold/module/telemetry/consent/consent.py:143`](../../../src/hscaffold/module/telemetry/consent/consent.py#L143). The statement reads the fields from the model, in [`src/hscaffold/module/telemetry/statement/statement.py:59`](../../../src/hscaffold/module/telemetry/statement/statement.py#L59).

```mermaid
sequenceDiagram
    participant M as HscaffoldCommand.main
    participant T as Telemetry.guard
    participant E as ErrorReport.guard
    participant Q as TelemetryQueue
    participant D as TelemetryDelivery thread
    M->>T: guard(app)
    T->>Q: _begin: remove or clear when off
    T->>E: run the command
    E-->>T: exit code
    T->>D: start thread, not awaited
    T->>Q: _end: add event
    T-->>M: same code
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +258406 | −252423 |
| [`src/hscaffold/command/.graphify/graph.svg`](../../../src/hscaffold/command/.graphify/graph.svg) | Modified | 🔄 generated | +5477 | −5084 |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [40-41](../../../src/hscaffold/command/README.md#L40), [76-77](../../../src/hscaffold/command/README.md#L76), [148-149](../../../src/hscaffold/command/README.md#L148), [513-529](../../../src/hscaffold/command/README.md#L513), [539](../../../src/hscaffold/command/README.md#L539), [560](../../../src/hscaffold/command/README.md#L560), [601-603](../../../src/hscaffold/command/README.md#L601), [619-620](../../../src/hscaffold/command/README.md#L619), [779-780](../../../src/hscaffold/command/README.md#L779) | +32 | −3 |
| [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py) | Modified | [22](../../../src/hscaffold/command/hscaffold.py#L22), [29](../../../src/hscaffold/command/hscaffold.py#L29), [41](../../../src/hscaffold/command/hscaffold.py#L41), [53](../../../src/hscaffold/command/hscaffold.py#L53), [61](../../../src/hscaffold/command/hscaffold.py#L61), [67](../../../src/hscaffold/command/hscaffold.py#L67), [78](../../../src/hscaffold/command/hscaffold.py#L78), [86](../../../src/hscaffold/command/hscaffold.py#L86), [97-98](../../../src/hscaffold/command/hscaffold.py#L97), [123](../../../src/hscaffold/command/hscaffold.py#L123), [135-136](../../../src/hscaffold/command/hscaffold.py#L135), [144](../../../src/hscaffold/command/hscaffold.py#L144) | +14 | −4 |
| [`src/hscaffold/command/telemetry/__init__.py`](../../../src/hscaffold/command/telemetry/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/command/telemetry/telemetry.py`](../../../src/hscaffold/command/telemetry/telemetry.py) | Added | [1-70](../../../src/hscaffold/command/telemetry/telemetry.py#L1) | +70 | −0 |
| [`src/hscaffold/core/.graphify/graph.svg`](../../../src/hscaffold/core/.graphify/graph.svg) | Modified | 🔄 generated | +10130 | −10078 |
| [`src/hscaffold/core/config/.graphify/graph.svg`](../../../src/hscaffold/core/config/.graphify/graph.svg) | Modified | 🔄 generated | +1451 | −1399 |
| [`src/hscaffold/core/config/README.md`](../../../src/hscaffold/core/config/README.md) | Modified | [174](../../../src/hscaffold/core/config/README.md#L174) | +1 | −0 |
| [`src/hscaffold/core/config/file.py`](../../../src/hscaffold/core/config/file.py) | Modified | [332-352](../../../src/hscaffold/core/config/file.py#L332), [446-448](../../../src/hscaffold/core/config/file.py#L446) | +24 | −0 |
| [`src/hscaffold/model/.graphify/graph.svg`](../../../src/hscaffold/model/.graphify/graph.svg) | Modified | 🔄 generated | +106554 | −105006 |
| [`src/hscaffold/model/core/config/.graphify/graph.svg`](../../../src/hscaffold/model/core/config/.graphify/graph.svg) | Modified | 🔄 generated | +5470 | −5371 |
| [`src/hscaffold/model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md) | Modified | [28-29](../../../src/hscaffold/model/core/config/README.md#L28), [137](../../../src/hscaffold/model/core/config/README.md#L137), [349](../../../src/hscaffold/model/core/config/README.md#L349) | +4 | −0 |
| [`src/hscaffold/model/core/config/harness/config/config.py`](../../../src/hscaffold/model/core/config/harness/config/config.py) | Modified | [15](../../../src/hscaffold/model/core/config/harness/config/config.py#L15), [39](../../../src/hscaffold/model/core/config/harness/config/config.py#L39), [52](../../../src/hscaffold/model/core/config/harness/config/config.py#L52), [143-161](../../../src/hscaffold/model/core/config/harness/config/config.py#L143) | +22 | −0 |
| [`src/hscaffold/model/core/config/harness/config/exception/__init__.py`](../../../src/hscaffold/model/core/config/harness/config/exception/__init__.py) | Modified | [8](../../../src/hscaffold/model/core/config/harness/config/exception/__init__.py#L8), [19](../../../src/hscaffold/model/core/config/harness/config/exception/__init__.py#L19) | +2 | −0 |
| [`src/hscaffold/model/core/config/harness/config/exception/harness_config_exceptions.py`](../../../src/hscaffold/model/core/config/harness/config/exception/harness_config_exceptions.py) | Modified | [27-30](../../../src/hscaffold/model/core/config/harness/config/exception/harness_config_exceptions.py#L27) | +4 | −0 |
| [`src/hscaffold/model/module/telemetry/.graphify/graph.svg`](../../../src/hscaffold/model/module/telemetry/.graphify/graph.svg) | Added | 🔄 generated | +1590 | −0 |
| [`src/hscaffold/model/module/telemetry/README.md`](../../../src/hscaffold/model/module/telemetry/README.md) | Added | [1-143](../../../src/hscaffold/model/module/telemetry/README.md#L1) | +143 | −0 |
| [`src/hscaffold/model/module/telemetry/__init__.py`](../../../src/hscaffold/model/module/telemetry/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/telemetry/enums.py`](../../../src/hscaffold/model/module/telemetry/enums.py) | Added | [1-49](../../../src/hscaffold/model/module/telemetry/enums.py#L1) | +49 | −0 |
| [`src/hscaffold/model/module/telemetry/event/__init__.py`](../../../src/hscaffold/model/module/telemetry/event/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/telemetry/event/event.py`](../../../src/hscaffold/model/module/telemetry/event/event.py) | Added | [1-131](../../../src/hscaffold/model/module/telemetry/event/event.py#L1) | +131 | −0 |
| [`src/hscaffold/model/module/telemetry/event/exception/__init__.py`](../../../src/hscaffold/model/module/telemetry/event/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/telemetry/event/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/telemetry/event/exception/telemetry_event_exceptions.py`](../../../src/hscaffold/model/module/telemetry/event/exception/telemetry_event_exceptions.py) | Added | [1-24](../../../src/hscaffold/model/module/telemetry/event/exception/telemetry_event_exceptions.py#L1) | +24 | −0 |
| [`src/hscaffold/model/module/telemetry/record/__init__.py`](../../../src/hscaffold/model/module/telemetry/record/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/telemetry/record/exception/__init__.py`](../../../src/hscaffold/model/module/telemetry/record/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/module/telemetry/record/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/module/telemetry/record/exception/telemetry_record_exceptions.py`](../../../src/hscaffold/model/module/telemetry/record/exception/telemetry_record_exceptions.py) | Added | [1-16](../../../src/hscaffold/model/module/telemetry/record/exception/telemetry_record_exceptions.py#L1) | +16 | −0 |
| [`src/hscaffold/model/module/telemetry/record/record.py`](../../../src/hscaffold/model/module/telemetry/record/record.py) | Added | [1-79](../../../src/hscaffold/model/module/telemetry/record/record.py#L1) | +79 | −0 |
| [`src/hscaffold/module/.graphify/graph.svg`](../../../src/hscaffold/module/.graphify/graph.svg) | Modified | 🔄 generated | +71211 | −66932 |
| [`src/hscaffold/module/telemetry/.graphify/graph.svg`](../../../src/hscaffold/module/telemetry/.graphify/graph.svg) | Added | 🔄 generated | +4741 | −0 |
| [`src/hscaffold/module/telemetry/README.md`](../../../src/hscaffold/module/telemetry/README.md) | Added | [1-202](../../../src/hscaffold/module/telemetry/README.md#L1) | +202 | −0 |
| [`src/hscaffold/module/telemetry/__init__.py`](../../../src/hscaffold/module/telemetry/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/telemetry/consent/__init__.py`](../../../src/hscaffold/module/telemetry/consent/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/telemetry/consent/consent.py`](../../../src/hscaffold/module/telemetry/consent/consent.py) | Added | [1-182](../../../src/hscaffold/module/telemetry/consent/consent.py#L1) | +182 | −0 |
| [`src/hscaffold/module/telemetry/delivery/__init__.py`](../../../src/hscaffold/module/telemetry/delivery/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/telemetry/delivery/delivery.py`](../../../src/hscaffold/module/telemetry/delivery/delivery.py) | Added | [1-108](../../../src/hscaffold/module/telemetry/delivery/delivery.py#L1) | +108 | −0 |
| [`src/hscaffold/module/telemetry/delivery/factory/__init__.py`](../../../src/hscaffold/module/telemetry/delivery/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/telemetry/delivery/factory/factory.py`](../../../src/hscaffold/module/telemetry/delivery/factory/factory.py) | Added | [1-55](../../../src/hscaffold/module/telemetry/delivery/factory/factory.py#L1) | +55 | −0 |
| [`src/hscaffold/module/telemetry/exception/__init__.py`](../../../src/hscaffold/module/telemetry/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/module/telemetry/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/module/telemetry/exception/telemetry_errors.py`](../../../src/hscaffold/module/telemetry/exception/telemetry_errors.py) | Added | [1-48](../../../src/hscaffold/module/telemetry/exception/telemetry_errors.py#L1) | +48 | −0 |
| [`src/hscaffold/module/telemetry/queue/__init__.py`](../../../src/hscaffold/module/telemetry/queue/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/telemetry/queue/queue.py`](../../../src/hscaffold/module/telemetry/queue/queue.py) | Added | [1-249](../../../src/hscaffold/module/telemetry/queue/queue.py#L1) | +249 | −0 |
| [`src/hscaffold/module/telemetry/statement/__init__.py`](../../../src/hscaffold/module/telemetry/statement/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/telemetry/statement/statement.py`](../../../src/hscaffold/module/telemetry/statement/statement.py) | Added | [1-76](../../../src/hscaffold/module/telemetry/statement/statement.py#L1) | +76 | −0 |
| [`src/hscaffold/module/telemetry/telemetry.py`](../../../src/hscaffold/module/telemetry/telemetry.py) | Added | [1-385](../../../src/hscaffold/module/telemetry/telemetry.py#L1) | +385 | −0 |
| [`tests/command/telemetry/test_main.py`](../../../tests/command/telemetry/test_main.py) | Added | [1-66](../../../tests/command/telemetry/test_main.py#L1) | +66 | −0 |
| [`tests/command/telemetry/test_telemetry.py`](../../../tests/command/telemetry/test_telemetry.py) | Added | [1-114](../../../tests/command/telemetry/test_telemetry.py#L1) | +114 | −0 |
| [`tests/core/config/test_telemetry_key.py`](../../../tests/core/config/test_telemetry_key.py) | Added | [1-112](../../../tests/core/config/test_telemetry_key.py#L1) | +112 | −0 |
| [`tests/core/credential/leak/test_token_leaks.py`](../../../tests/core/credential/leak/test_token_leaks.py) | Modified | [9](../../../tests/core/credential/leak/test_token_leaks.py#L9), [43](../../../tests/core/credential/leak/test_token_leaks.py#L43), [46](../../../tests/core/credential/leak/test_token_leaks.py#L46) | +3 | −4 |
| [`tests/model/core/config/harness/config/test_config.py`](../../../tests/model/core/config/harness/config/test_config.py) | Modified | [4](../../../tests/model/core/config/harness/config/test_config.py#L4), [18](../../../tests/model/core/config/harness/config/test_config.py#L18), [300-310](../../../tests/model/core/config/harness/config/test_config.py#L300), [358-397](../../../tests/model/core/config/harness/config/test_config.py#L358) | +53 | −2 |
| [`tests/model/module/telemetry/event/test_event.py`](../../../tests/model/module/telemetry/event/test_event.py) | Added | [1-193](../../../tests/model/module/telemetry/event/test_event.py#L1) | +193 | −0 |
| [`tests/model/module/telemetry/record/test_record.py`](../../../tests/model/module/telemetry/record/test_record.py) | Added | [1-104](../../../tests/model/module/telemetry/record/test_record.py#L1) | +104 | −0 |
| [`tests/model/module/telemetry/test_enums.py`](../../../tests/model/module/telemetry/test_enums.py) | Added | [1-45](../../../tests/model/module/telemetry/test_enums.py#L1) | +45 | −0 |
| [`tests/module/telemetry/consent/test_consent.py`](../../../tests/module/telemetry/consent/test_consent.py) | Added | [1-187](../../../tests/module/telemetry/consent/test_consent.py#L1) | +187 | −0 |
| [`tests/module/telemetry/delivery/factory/test_factory.py`](../../../tests/module/telemetry/delivery/factory/test_factory.py) | Added | [1-23](../../../tests/module/telemetry/delivery/factory/test_factory.py#L1) | +23 | −0 |
| [`tests/module/telemetry/delivery/test_delivery.py`](../../../tests/module/telemetry/delivery/test_delivery.py) | Added | [1-165](../../../tests/module/telemetry/delivery/test_delivery.py#L1) | +165 | −0 |
| [`tests/module/telemetry/exception/test_telemetry_errors.py`](../../../tests/module/telemetry/exception/test_telemetry_errors.py) | Added | [1-48](../../../tests/module/telemetry/exception/test_telemetry_errors.py#L1) | +48 | −0 |
| [`tests/module/telemetry/queue/test_queue.py`](../../../tests/module/telemetry/queue/test_queue.py) | Added | [1-185](../../../tests/module/telemetry/queue/test_queue.py#L1) | +185 | −0 |
| [`tests/module/telemetry/statement/test_statement.py`](../../../tests/module/telemetry/statement/test_statement.py) | Added | [1-82](../../../tests/module/telemetry/statement/test_statement.py#L1) | +82 | −0 |
| [`tests/module/telemetry/telemetry/test_decision.py`](../../../tests/module/telemetry/telemetry/test_decision.py) | Added | [1-136](../../../tests/module/telemetry/telemetry/test_decision.py#L1) | +136 | −0 |
| [`tests/module/telemetry/telemetry/test_guard.py`](../../../tests/module/telemetry/telemetry/test_guard.py) | Added | [1-262](../../../tests/module/telemetry/telemetry/test_guard.py#L1) | +262 | −0 |
| [`tests/telemetry/collector/server.py`](../../../tests/telemetry/collector/server.py) | Added | [1-81](../../../tests/telemetry/collector/server.py#L1) | +81 | −0 |
| [`tests/telemetry/conftest.py`](../../../tests/telemetry/conftest.py) | Added | [1-79](../../../tests/telemetry/conftest.py#L1) | +79 | −0 |
| [`tests/telemetry/run/session.py`](../../../tests/telemetry/run/session.py) | Added | [1-137](../../../tests/telemetry/run/session.py#L1) | +137 | −0 |
| [`tests/telemetry/test_agreement.py`](../../../tests/telemetry/test_agreement.py) | Added | [1-93](../../../tests/telemetry/test_agreement.py#L1) | +93 | −0 |
| [`tests/telemetry/test_content.py`](../../../tests/telemetry/test_content.py) | Added | [1-90](../../../tests/telemetry/test_content.py#L1) | +90 | −0 |
| [`tests/telemetry/test_default.py`](../../../tests/telemetry/test_default.py) | Added | [1-55](../../../tests/telemetry/test_default.py#L1) | +55 | −0 |
| [`tests/telemetry/test_silence.py`](../../../tests/telemetry/test_silence.py) | Added | [1-77](../../../tests/telemetry/test_silence.py#L1) | +77 | −0 |
| [`tests/telemetry/test_trouble.py`](../../../tests/telemetry/test_trouble.py) | Added | [1-59](../../../tests/telemetry/test_trouble.py#L1) | +59 | −0 |
| **69 files** | | | **+469444** | **−446306** |
<!-- /changes -->

- [`src/hscaffold/model/module/telemetry/`](../../../src/hscaffold/model/module/telemetry/enums.py): the enums, the frozen `TelemetryEvent` (lines [`20-48`](../../../src/hscaffold/model/module/telemetry/event/event.py#L20-L48)) and the machine `TelemetryRecord`, with their exceptions that never quote a value.
- [`src/hscaffold/module/telemetry/`](../../../src/hscaffold/module/telemetry/telemetry.py): the decision and guard, the queue, the delivery and its factory, the statement, the consent flow and the error family.
- [`src/hscaffold/command/telemetry/telemetry.py`](../../../src/hscaffold/command/telemetry/telemetry.py), lines [`36-70`](../../../src/hscaffold/command/telemetry/telemetry.py#L36-L70): the `telemetry` group with `on` and `off`.
- [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py), lines [`67`](../../../src/hscaffold/command/hscaffold.py#L67), [`86`](../../../src/hscaffold/command/hscaffold.py#L86), [`123`](../../../src/hscaffold/command/hscaffold.py#L123) and [`144`](../../../src/hscaffold/command/hscaffold.py#L144): the shared instance, the naming, the registration and the guard.
- [`src/hscaffold/core/config/file.py`](../../../src/hscaffold/core/config/file.py), lines [`332-352`](../../../src/hscaffold/core/config/file.py#L332-L352) and [`446-448`](../../../src/hscaffold/core/config/file.py#L446-L448): the quiet reading, and the refusal of a non-boolean telemetry value in `write_keys`.
- [`src/hscaffold/model/core/config/harness/config/config.py`](../../../src/hscaffold/model/core/config/harness/config/config.py), lines [`52`](../../../src/hscaffold/model/core/config/harness/config/config.py#L52) and [`143-161`](../../../src/hscaffold/model/core/config/harness/config/config.py#L143-L161): the optional `telemetry` field, default `None` so today's files keep their bytes.
- [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md), the READMEs of the config and telemetry folders and the `.graphify` graphs: documentation of the above.
- [`tests/telemetry/`](../../../tests/telemetry/conftest.py): acceptance tests with a local collector, one file per group of criteria. The unit tests under `tests/model`, `tests/module`, `tests/command` and `tests/core` mirror the source folders.
- [`tests/core/credential/leak/test_token_leaks.py`](../../../tests/core/credential/leak/test_token_leaks.py), line [`46`](../../../tests/core/credential/leak/test_token_leaks.py#L46): the keyring fixture is isolated, no assertion changed.
- [`tests/model/core/config/harness/config/test_config.py`](../../../tests/model/core/config/harness/config/test_config.py): `telemetry` is added to the schema field list.

## 🧪 How to test it

```bash
uv run pytest tests/telemetry tests/module/telemetry tests/model/module/telemetry tests/command/telemetry tests/core/config -n 2
uv run pytest tests/convention -n 2
uv run ruff check src/hscaffold tests
uv run mypy src/hscaffold
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): the full run is green, 19358 passed.
- [mypy](tests-evidences/mypy.txt): clean.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): pass.
- [onto develop](tests-evidences/onto-develop.txt): the ticket's changes merged onto `origin/develop` pass.
- [ticket references](tests-evidences/ticket-refs.txt) and [structure with open tickets](tests-evidences/structure-with-open-tickets.txt): pass.
- [verdict](tests-evidences/verdict.json): every check passed.

## 🧐 Assumptions accepted

- The roadmap row names no use case or rule, so the criteria cite REQ-T01-08 and D50.
- The key `telemetry`, `HSCAFFOLD_TELEMETRY`, the outcome classes and the system family are kept as Proposed.
- D50 is followed over NFR-PRIV-01's older "no telemetry"; the budget of zero calls with telemetry off holds.
- There is no production collector address: it comes from `HSCAFFOLD_TELEMETRY_COLLECTOR` with no default, and nothing is queued or sent until one is set.
- The code goes in `model/module/telemetry`, `module/telemetry` and `command/telemetry`, because D54 and the layer-imports test refuse a folder beside the layers.
- The key in a shared `harness.yaml` is not consent, so a consent recorded on the person's machine is also required.
- A CI run or an input that is no terminal never counts, and the off values are off, false, no and 0.
- Events are queued when a command ends and sent by the next command in a daemon thread nobody waits for, with at most 500 events per project under `~/.hscaffold/telemetry/<digest>`.
- Turning on or off rewrites `harness.yaml` through `write_keys` and loses its comments, as the interview already does.
- The command name is the top-level registered one, and `--version`, the bare help and unknown commands are not counted.
- The adapters in use, which D50 names, are left out because REQ-T01-08 lists four fields.
- Worker assumptions: the keyring failures were test pollution and are isolated; the mypy errors are resolved; the model turns None into the default on load while `write_keys` refuses a non-boolean value, None included; the exit codes of `telemetry` come from the error classes (busy 1, project missing and unattended 2); K20's edits were copied from the ticket home into the worktree, a process note.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/README.md`](../../../src/hscaffold/module/README.md), [`src/hscaffold/model/README.md`](../../../src/hscaffold/model/README.md), [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) | List the telemetry module and its models: `module/README.md` still says "five of the eight modules", and the trees of the three leave out `telemetry/`. |
| [`src/hscaffold/command/telemetry/telemetry.py`](../../../src/hscaffold/command/telemetry/telemetry.py) | The Notes of `TelemetryCommand` leave out exit code 1 for `SETelemetryBusyError`, which `command/README.md` already says. |
| [`tests/core/config/test_telemetry_key.py`](../../../tests/core/config/test_telemetry_key.py) | Add a test that `write_keys({"telemetry": None})` raises `SEHarnessFileKeyInvalid` and leaves the file unchanged. |
| [`src/hscaffold/module/telemetry/telemetry.py`](../../../src/hscaffold/module/telemetry/telemetry.py), [`src/hscaffold/module/telemetry/consent/consent.py`](../../../src/hscaffold/module/telemetry/consent/consent.py) | `Telemetry` and `TelemetryConsentFlow` both expose `turn_on` and `turn_off` with no shared base: rename or add a small base. |
| [`tests/command/telemetry/test_main.py`](../../../tests/command/telemetry/test_main.py) | Add one run of a real command through `HscaffoldCommand.main`, key on, consent granted and a local collector. |
| [`src/hscaffold/module/telemetry/telemetry.py`](../../../src/hscaffold/module/telemetry/telemetry.py) | `harness.yaml` is read up to five times per command with the key on: read it once per run. |
