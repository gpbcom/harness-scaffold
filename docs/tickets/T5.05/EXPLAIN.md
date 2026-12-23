# 🎫 T5.05: Progress report every two minutes

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Builds a progress report every report interval (two minutes by default): one line per agent with its task, what it is doing, its result and its tokens, plus the CPU and RAM of the machine.
- Prints the report in the terminal kit's colours, or as plain text with no colour code and no cursor movement when output is piped or `NO_COLOR` is set.
- Shows `not known` for a figure that cannot be read, and still prints the report.
- Gates new agent starts on the agent count, the CPU and the memory limits. A running agent is never stopped.
- Not wired yet: `orchestrator.*` cannot be set in `harness.yaml`, and no `ProgressSource` reads the run journal. Both are left to T5.07.

## 🏗️ How it works

1. **Settings:** `OrchestratorConfig` holds `max-agents`, `max-cpu-percent`, `max-memory-percent` and `report-interval-s`, each with its own validator, in [`src/hscaffold/models/config/orchestrator/config.py:19`](../../../src/hscaffold/models/config/orchestrator/config.py#L19) (validators from [line 46](../../../src/hscaffold/models/config/orchestrator/config.py#L46)).
2. **Machine reading:** `MachineMeter` reads CPU and memory through `psutil`, or through injected readers in tests, and turns a failed or wrong reading into `None`, in [`src/hscaffold/orchestrator/machines/meter.py:14`](../../../src/hscaffold/orchestrator/machines/meter.py#L14). Memory used is total minus available ([`meter.py:60`](../../../src/hscaffold/orchestrator/machines/meter.py#L60)). `read()` returns a `MachineReading` ([`meter.py:119`](../../../src/hscaffold/orchestrator/machines/meter.py#L119)).
3. **Data models:** `MachineReading` ([`machine_reading.py:18`](../../../src/hscaffold/models/progress/machine_readings/machine_reading.py#L18)), `ProgressAgentLine` ([`agent_line.py:22`](../../../src/hscaffold/models/progress/agent_lines/agent_line.py#L22)), `RunSnapshot` ([`run_snapshot.py:26`](../../../src/hscaffold/models/progress/run_snapshots/run_snapshot.py#L26)) and `ProgressReport` ([`report.py:23`](../../../src/hscaffold/models/progress/reports/report.py#L23)) are frozen Pydantic models. A figure that is not known is `None`.
4. **Source:** `ProgressSource` is the abstract contract that returns a `RunSnapshot`, in [`src/hscaffold/orchestrator/progress/sources/source.py:10`](../../../src/hscaffold/orchestrator/progress/sources/source.py#L10). Only a test stand-in implements it today.
5. **Reporter:** `ProgressReporter.tick()` reads the clock once and returns early, with the clock started, when it is not armed ([`reporter.py:99`](../../../src/hscaffold/orchestrator/progress/reporter.py#L99)). When the interval has passed it calls `report_now()` ([`reporter.py:88`](../../../src/hscaffold/orchestrator/progress/reporter.py#L88)), which calls `build_report()` ([`reporter.py:72`](../../../src/hscaffold/orchestrator/progress/reporter.py#L72)). That reads the source, logs a warning and carries on without a snapshot when it fails, and reads the meter.
6. **Printer:** `ProgressReportPrinter.lines()` builds the text lines, header, rule, aligned table, rule and machine line, in [`src/hscaffold/terminal/progress/report.py:197`](../../../src/hscaffold/terminal/progress/report.py#L197). `_is_narrow()` picks the narrow layout ([`report.py:122`](../../../src/hscaffold/terminal/progress/report.py#L122)). `print_report()` writes the lines as they are in plain mode, and styles the rules and badges in rich mode ([`report.py:217`](../../../src/hscaffold/terminal/progress/report.py#L217)).
7. **Gate:** `LimitGate.over_machine_limit()` reads the machine and is true when a known CPU or memory figure is at its limit ([`gate.py:46`](../../../src/hscaffold/orchestrator/limits/gate.py#L46)). `startable()` returns 0 over a limit and otherwise the ready tasks capped by `max_agents` minus the running agents ([`gate.py:75`](../../../src/hscaffold/orchestrator/limits/gate.py#L75)). `may_start()` asks for one ([`gate.py:91`](../../../src/hscaffold/orchestrator/limits/gate.py#L91)). Nothing in the gate stops an agent.

```mermaid
flowchart LR
    Source[ProgressSource] --> Reporter[ProgressReporter]
    Meter[MachineMeter] --> Reporter
    Reporter --> Printer[ProgressReportPrinter]
    Meter --> Gate[LimitGate]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [9](../../../pyproject.toml#L9), [49](../../../pyproject.toml#L49) | +2 | −1 |
| [`src/hscaffold/models/config/README.md`](../../../src/hscaffold/models/config/README.md) | Modified | [19-21](../../../src/hscaffold/models/config/README.md#L19), [50](../../../src/hscaffold/models/config/README.md#L50), [66-67](../../../src/hscaffold/models/config/README.md#L66), [97-102](../../../src/hscaffold/models/config/README.md#L97), [134-137](../../../src/hscaffold/models/config/README.md#L134), [170-175](../../../src/hscaffold/models/config/README.md#L170), [190](../../../src/hscaffold/models/config/README.md#L190), [205](../../../src/hscaffold/models/config/README.md#L205), [237-241](../../../src/hscaffold/models/config/README.md#L237), [292-294](../../../src/hscaffold/models/config/README.md#L292) | +32 | −3 |
| [`src/hscaffold/models/config/orchestrator/__init__.py`](../../../src/hscaffold/models/config/orchestrator/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/config/orchestrator/config.py`](../../../src/hscaffold/models/config/orchestrator/config.py) | Added | [1-139](../../../src/hscaffold/models/config/orchestrator/config.py#L1) | +139 | −0 |
| [`src/hscaffold/models/config/orchestrator/exceptions/__init__.py`](../../../src/hscaffold/models/config/orchestrator/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/config/orchestrator/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/config/orchestrator/exceptions/orchestrator_config_exceptions.py`](../../../src/hscaffold/models/config/orchestrator/exceptions/orchestrator_config_exceptions.py) | Added | [1-24](../../../src/hscaffold/models/config/orchestrator/exceptions/orchestrator_config_exceptions.py#L1) | +24 | −0 |
| [`src/hscaffold/models/progress/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/models/progress/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +86 | −0 |
| [`src/hscaffold/models/progress/.graphify/graph.svg`](../../../src/hscaffold/models/progress/.graphify/graph.svg) | Added | 🔄 generated | +4057 | −0 |
| [`src/hscaffold/models/progress/README.md`](../../../src/hscaffold/models/progress/README.md) | Added | [1-199](../../../src/hscaffold/models/progress/README.md#L1) | +199 | −0 |
| [`src/hscaffold/models/progress/__init__.py`](../../../src/hscaffold/models/progress/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/progress/agent_lines/__init__.py`](../../../src/hscaffold/models/progress/agent_lines/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/progress/agent_lines/agent_line.py`](../../../src/hscaffold/models/progress/agent_lines/agent_line.py) | Added | [1-191](../../../src/hscaffold/models/progress/agent_lines/agent_line.py#L1) | +191 | −0 |
| [`src/hscaffold/models/progress/agent_lines/enums.py`](../../../src/hscaffold/models/progress/agent_lines/enums.py) | Added | [1-17](../../../src/hscaffold/models/progress/agent_lines/enums.py#L1) | +17 | −0 |
| [`src/hscaffold/models/progress/agent_lines/exceptions/__init__.py`](../../../src/hscaffold/models/progress/agent_lines/exceptions/__init__.py) | Added | [1-23](../../../src/hscaffold/models/progress/agent_lines/exceptions/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/models/progress/agent_lines/exceptions/progress_agent_line_exceptions.py`](../../../src/hscaffold/models/progress/agent_lines/exceptions/progress_agent_line_exceptions.py) | Added | [1-35](../../../src/hscaffold/models/progress/agent_lines/exceptions/progress_agent_line_exceptions.py#L1) | +35 | −0 |
| [`src/hscaffold/models/progress/machine_readings/__init__.py`](../../../src/hscaffold/models/progress/machine_readings/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/progress/machine_readings/exceptions/__init__.py`](../../../src/hscaffold/models/progress/machine_readings/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/progress/machine_readings/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/progress/machine_readings/exceptions/machine_reading_exceptions.py`](../../../src/hscaffold/models/progress/machine_readings/exceptions/machine_reading_exceptions.py) | Added | [1-23](../../../src/hscaffold/models/progress/machine_readings/exceptions/machine_reading_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/models/progress/machine_readings/machine_reading.py`](../../../src/hscaffold/models/progress/machine_readings/machine_reading.py) | Added | [1-141](../../../src/hscaffold/models/progress/machine_readings/machine_reading.py#L1) | +141 | −0 |
| [`src/hscaffold/models/progress/reports/__init__.py`](../../../src/hscaffold/models/progress/reports/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/progress/reports/exceptions/__init__.py`](../../../src/hscaffold/models/progress/reports/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/progress/reports/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/progress/reports/exceptions/progress_report_exceptions.py`](../../../src/hscaffold/models/progress/reports/exceptions/progress_report_exceptions.py) | Added | [1-23](../../../src/hscaffold/models/progress/reports/exceptions/progress_report_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/models/progress/reports/report.py`](../../../src/hscaffold/models/progress/reports/report.py) | Added | [1-165](../../../src/hscaffold/models/progress/reports/report.py#L1) | +165 | −0 |
| [`src/hscaffold/models/progress/run_snapshots/__init__.py`](../../../src/hscaffold/models/progress/run_snapshots/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/progress/run_snapshots/exceptions/__init__.py`](../../../src/hscaffold/models/progress/run_snapshots/exceptions/__init__.py) | Added | [1-29](../../../src/hscaffold/models/progress/run_snapshots/exceptions/__init__.py#L1) | +29 | −0 |
| [`src/hscaffold/models/progress/run_snapshots/exceptions/run_snapshot_exceptions.py`](../../../src/hscaffold/models/progress/run_snapshots/exceptions/run_snapshot_exceptions.py) | Added | [1-47](../../../src/hscaffold/models/progress/run_snapshots/exceptions/run_snapshot_exceptions.py#L1) | +47 | −0 |
| [`src/hscaffold/models/progress/run_snapshots/run_snapshot.py`](../../../src/hscaffold/models/progress/run_snapshots/run_snapshot.py) | Added | [1-252](../../../src/hscaffold/models/progress/run_snapshots/run_snapshot.py#L1) | +252 | −0 |
| [`src/hscaffold/orchestrator/README.md`](../../../src/hscaffold/orchestrator/README.md) | Modified | [23-24](../../../src/hscaffold/orchestrator/README.md#L23), [58-59](../../../src/hscaffold/orchestrator/README.md#L58), [80-82](../../../src/hscaffold/orchestrator/README.md#L80), [287-338](../../../src/hscaffold/orchestrator/README.md#L287), [346-347](../../../src/hscaffold/orchestrator/README.md#L346), [362](../../../src/hscaffold/orchestrator/README.md#L362), [372](../../../src/hscaffold/orchestrator/README.md#L372), [376-391](../../../src/hscaffold/orchestrator/README.md#L376), [394-395](../../../src/hscaffold/orchestrator/README.md#L394), [397](../../../src/hscaffold/orchestrator/README.md#L397), [399](../../../src/hscaffold/orchestrator/README.md#L399), [402-403](../../../src/hscaffold/orchestrator/README.md#L402), [405](../../../src/hscaffold/orchestrator/README.md#L405), [441-446](../../../src/hscaffold/orchestrator/README.md#L441) | +92 | −14 |
| [`src/hscaffold/orchestrator/limits/__init__.py`](../../../src/hscaffold/orchestrator/limits/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/orchestrator/limits/gate.py`](../../../src/hscaffold/orchestrator/limits/gate.py) | Added | [1-100](../../../src/hscaffold/orchestrator/limits/gate.py#L1) | +100 | −0 |
| [`src/hscaffold/orchestrator/machines/__init__.py`](../../../src/hscaffold/orchestrator/machines/__init__.py) | Added | [1](../../../src/hscaffold/orchestrator/machines/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/orchestrator/machines/meter.py`](../../../src/hscaffold/orchestrator/machines/meter.py) | Added | [1-128](../../../src/hscaffold/orchestrator/machines/meter.py#L1) | +128 | −0 |
| [`src/hscaffold/orchestrator/progress/__init__.py`](../../../src/hscaffold/orchestrator/progress/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/orchestrator/progress/exceptions/__init__.py`](../../../src/hscaffold/orchestrator/progress/exceptions/__init__.py) | Added | [1-8](../../../src/hscaffold/orchestrator/progress/exceptions/__init__.py#L1) | +8 | −0 |
| [`src/hscaffold/orchestrator/progress/exceptions/progress_errors.py`](../../../src/hscaffold/orchestrator/progress/exceptions/progress_errors.py) | Added | [1-12](../../../src/hscaffold/orchestrator/progress/exceptions/progress_errors.py#L1) | +12 | −0 |
| [`src/hscaffold/orchestrator/progress/reporter.py`](../../../src/hscaffold/orchestrator/progress/reporter.py) | Added | [1-116](../../../src/hscaffold/orchestrator/progress/reporter.py#L1) | +116 | −0 |
| [`src/hscaffold/orchestrator/progress/sources/__init__.py`](../../../src/hscaffold/orchestrator/progress/sources/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/orchestrator/progress/sources/source.py`](../../../src/hscaffold/orchestrator/progress/sources/source.py) | Added | [1-26](../../../src/hscaffold/orchestrator/progress/sources/source.py#L1) | +26 | −0 |
| [`src/hscaffold/terminal/README.md`](../../../src/hscaffold/terminal/README.md) | Modified | [23-24](../../../src/hscaffold/terminal/README.md#L23), [55](../../../src/hscaffold/terminal/README.md#L55), [89-92](../../../src/hscaffold/terminal/README.md#L89), [114-115](../../../src/hscaffold/terminal/README.md#L114), [142-148](../../../src/hscaffold/terminal/README.md#L142), [152](../../../src/hscaffold/terminal/README.md#L152), [155](../../../src/hscaffold/terminal/README.md#L155), [159](../../../src/hscaffold/terminal/README.md#L159), [203](../../../src/hscaffold/terminal/README.md#L203), [267-269](../../../src/hscaffold/terminal/README.md#L267) | +23 | −4 |
| [`src/hscaffold/terminal/progress/report.py`](../../../src/hscaffold/terminal/progress/report.py) | Added | [1-245](../../../src/hscaffold/terminal/progress/report.py#L1) | +245 | −0 |
| [`tests/models/config/orchestrator/test_config.py`](../../../tests/models/config/orchestrator/test_config.py) | Added | [1-99](../../../tests/models/config/orchestrator/test_config.py#L1) | +99 | −0 |
| [`tests/models/progress/agent_lines/test_agent_line.py`](../../../tests/models/progress/agent_lines/test_agent_line.py) | Added | [1-157](../../../tests/models/progress/agent_lines/test_agent_line.py#L1) | +157 | −0 |
| [`tests/models/progress/agent_lines/test_enums.py`](../../../tests/models/progress/agent_lines/test_enums.py) | Added | [1-32](../../../tests/models/progress/agent_lines/test_enums.py#L1) | +32 | −0 |
| [`tests/models/progress/machine_readings/test_machine_reading.py`](../../../tests/models/progress/machine_readings/test_machine_reading.py) | Added | [1-140](../../../tests/models/progress/machine_readings/test_machine_reading.py#L1) | +140 | −0 |
| [`tests/models/progress/reports/test_report.py`](../../../tests/models/progress/reports/test_report.py) | Added | [1-139](../../../tests/models/progress/reports/test_report.py#L1) | +139 | −0 |
| [`tests/models/progress/run_snapshots/test_run_snapshot.py`](../../../tests/models/progress/run_snapshots/test_run_snapshot.py) | Added | [1-201](../../../tests/models/progress/run_snapshots/test_run_snapshot.py#L1) | +201 | −0 |
| [`tests/orchestrator/limits/test_gate.py`](../../../tests/orchestrator/limits/test_gate.py) | Added | [1-111](../../../tests/orchestrator/limits/test_gate.py#L1) | +111 | −0 |
| [`tests/orchestrator/machines/test_meter.py`](../../../tests/orchestrator/machines/test_meter.py) | Added | [1-93](../../../tests/orchestrator/machines/test_meter.py#L1) | +93 | −0 |
| [`tests/orchestrator/progress/conftest.py`](../../../tests/orchestrator/progress/conftest.py) | Added | [1-91](../../../tests/orchestrator/progress/conftest.py#L1) | +91 | −0 |
| [`tests/orchestrator/progress/exceptions/test_progress_errors.py`](../../../tests/orchestrator/progress/exceptions/test_progress_errors.py) | Added | [1-25](../../../tests/orchestrator/progress/exceptions/test_progress_errors.py#L1) | +25 | −0 |
| [`tests/orchestrator/progress/source_stand_in.py`](../../../tests/orchestrator/progress/source_stand_in.py) | Added | [1-22](../../../tests/orchestrator/progress/source_stand_in.py#L1) | +22 | −0 |
| [`tests/orchestrator/progress/test_reporter.py`](../../../tests/orchestrator/progress/test_reporter.py) | Added | [1-199](../../../tests/orchestrator/progress/test_reporter.py#L1) | +199 | −0 |
| [`tests/terminal/progress/test_report.py`](../../../tests/terminal/progress/test_report.py) | Added | [1-206](../../../tests/terminal/progress/test_report.py#L1) | +206 | −0 |
| [`uv.lock`](../../../uv.lock) | Modified | 🔄 generated | +41 | −0 |
| **54 files** | | | **+7843** | **−22** |
<!-- /changes -->

- [`src/hscaffold/models/config/orchestrator/`](../../../src/hscaffold/models/config/orchestrator/config.py): the new `OrchestratorConfig` section and its exceptions, so limits and interval have bounds.
- [`src/hscaffold/models/progress/`](../../../src/hscaffold/models/progress/README.md): the four report models with their exceptions and enum, and a README with a diagram.
- [`src/hscaffold/orchestrator/machines/meter.py`](../../../src/hscaffold/orchestrator/machines/meter.py): the machine meter.
- [`src/hscaffold/orchestrator/limits/gate.py`](../../../src/hscaffold/orchestrator/limits/gate.py): the limit gate.
- [`src/hscaffold/orchestrator/progress/`](../../../src/hscaffold/orchestrator/progress/reporter.py): the reporter, the source contract and the error family.
- [`src/hscaffold/terminal/progress/report.py`](../../../src/hscaffold/terminal/progress/report.py): the printer, plain and rich.
- [`src/hscaffold/models/config/README.md`](../../../src/hscaffold/models/config/README.md), [`src/hscaffold/orchestrator/README.md`](../../../src/hscaffold/orchestrator/README.md), [`src/hscaffold/terminal/README.md`](../../../src/hscaffold/terminal/README.md): documentation of the new parts (TKT-29).
- [`pyproject.toml`](../../../pyproject.toml) and [`uv.lock`](../../../uv.lock): the dependency changes the meter needs.
- `tests/`: [`test_config.py`](../../../tests/models/config/orchestrator/test_config.py), [`test_report.py` (models)](../../../tests/models/progress/reports/test_report.py), [`test_meter.py`](../../../tests/orchestrator/machines/test_meter.py), [`test_gate.py`](../../../tests/orchestrator/limits/test_gate.py), [`test_reporter.py`](../../../tests/orchestrator/progress/test_reporter.py), [`test_report.py` (printer)](../../../tests/terminal/progress/test_report.py) and the model, enum and error tests beside them.

## 🧪 How to test it

```bash
uv run pytest tests/models/progress tests/models/config/orchestrator tests/orchestrator/machines tests/orchestrator/limits tests/orchestrator/progress tests/terminal/progress -n 2
uv run mypy src tests
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 9697 passed, 15 skipped.
- [Harness suite](tests-evidences/pytest-harness.txt): 3347 passed.
- [mypy](tests-evidences/mypy.txt): passes on 1568 files.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): pass.
- [Verdict](tests-evidences/verdict.json): `passed: true`.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`tests-evidences/`](tests-evidences/verdict.json) | All the evidence is from Linux. A pull request to develop runs only ubuntu-latest unless it carries the `full-matrix` label. Add the label, or confirm on the next scheduled full matrix, so that Windows and macOS run the meter and the printer tests. |
| [`src/hscaffold/models/config/orchestrator/config.py`](../../../src/hscaffold/models/config/orchestrator/config.py) | Each validator returns a literal default (8, 85, 80, 120) that repeats the Field default. Read the default from the field or from a ClassVar that both use. |
| [`src/hscaffold/models/config/README.md`](../../../src/hscaffold/models/config/README.md) | `orchestrator.*` cannot be set in harness.yaml yet: HarnessConfig has no `orchestrator` field. Record the wiring (the field and a journal-backed ProgressSource) as an explicit task of T5.07, or as a lesson. |
| [`src/hscaffold/models/progress/reports/report.py`](../../../src/hscaffold/models/progress/reports/report.py) (and the other progress models) | The progress models serialise snake_case keys while their `limits` serialise kebab-case. Give them the kebab-case alias generator if they are ever written to a file. |
| [`src/hscaffold/terminal/progress/report.py`](../../../src/hscaffold/terminal/progress/report.py) | `print_report` finds the badge with `line.find(badge)` and relies on agents starting at index 3. Pass the offset from `_table`, or guard `start >= 0`. `STATE_KINDS` could be a match/case. |
| [`src/hscaffold/orchestrator/limits/gate.py`](../../../src/hscaffold/orchestrator/limits/gate.py), [`src/hscaffold/orchestrator/machines/meter.py`](../../../src/hscaffold/orchestrator/machines/meter.py) | Each gate call samples the CPU and blocks for 0.1 s. When T5.07 wires the gate in, read the machine once per scheduling pass. |
| [`src/hscaffold/orchestrator/README.md`](../../../src/hscaffold/orchestrator/README.md) | The Mermaid flowchart at line 327 still labels the node `ProgressSource: journal`. Relabel it to match the prose. |
| [`src/hscaffold/models/progress/README.md`](../../../src/hscaffold/models/progress/README.md) | Line 21 is well over 120 characters. Re-wrap the status note. |
