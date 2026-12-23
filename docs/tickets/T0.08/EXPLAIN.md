# 🎫 T0.08: Logging and error messages

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Logs go to stderr at the level `HSCAFFOLD_LOG_LEVEL` names, WARNING by default, so stdout is the same at every level.
- Every engine exception has a cause, an action and an exit code (1 for a failed run, 2 for an invalid input).
- A failure the tool foresaw prints its cause and action on two lines of stderr and ends with its exit code.
- A registered secret is masked in every log line and every error report.

## 🏗️ How it works

1. **Entry:** the console script calls `HscaffoldCommand.main`, which builds one `SecretMask` and configures logging, in [`src/hscaffold/commands/hscaffold_command.py:92-95`](../../../src/hscaffold/commands/hscaffold_command.py#L92-L95).
2. **Mask:** `SecretMask` keeps a set of secrets, registers them without logging the value ([`secret_mask.py:34`](../../../src/hscaffold/terminal/secret_mask.py#L34)) and replaces them with `***`, longest first ([`secret_mask.py:49`](../../../src/hscaffold/terminal/secret_mask.py#L49)).
3. **Log set-up:** `LogSetup` reads the variable, strips and upper-cases it ([`log_setup.py:63`](../../../src/hscaffold/terminal/log_setup.py#L63)) and gives the level, WARNING when unset or unknown ([`log_setup.py:85`](../../../src/hscaffold/terminal/log_setup.py#L85)).
4. **Handler:** `configure` replaces its own handler on the `hscaffold` logger only, adds the mask as a filter and, for an unknown name, logs a warning that never quotes the value, in [`log_setup.py:95-123`](../../../src/hscaffold/terminal/log_setup.py#L95-L123).
5. **Filter:** every record is masked in message, exception text and stack by [`secret_mask.py:65`](../../../src/hscaffold/terminal/secret_mask.py#L65).
6. **Guard:** `ErrorReport.guard` runs the Typer application and catches `SEException` ([`error_report.py:52-67`](../../../src/hscaffold/terminal/error_report.py#L52-L67)). `main` then exits with the code it returns ([`hscaffold_command.py:96`](../../../src/hscaffold/commands/hscaffold_command.py#L96)).
7. **Report:** `write` prints the masked cause and action on stderr and logs only the type name and exit code, in [`error_report.py:36`](../../../src/hscaffold/terminal/error_report.py#L36).
8. **Exceptions:** `SEException` builds its message from `cause` and `action` ([`base_exceptions.py:21-52`](../../../src/hscaffold/exceptions/base_exceptions.py#L21-L52)). `SEError` exits 1 ([`base_exceptions.py:55`](../../../src/hscaffold/exceptions/base_exceptions.py#L55)) and `SEInvalidModelException` exits 2 ([`base_exceptions.py:65`](../../../src/hscaffold/exceptions/base_exceptions.py#L65)), using [`ExitCode`](../../../src/hscaffold/exceptions/enums.py#L8).

```mermaid
flowchart LR
    main[HscaffoldCommand.main] --> mask[SecretMask]
    main --> setup[LogSetup.configure]
    main --> guard[ErrorReport.guard]
    guard --> app[Typer application]
    app -. SEException .-> guard
    guard --> exit[sys.exit code]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +46 | −26 |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +2467 | −905 |
| [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) | Modified | [19-22](../../../src/hscaffold/README.md#L19), [65-67](../../../src/hscaffold/README.md#L65), [77-78](../../../src/hscaffold/README.md#L77), [81-83](../../../src/hscaffold/README.md#L81), [94-95](../../../src/hscaffold/README.md#L94), [103-104](../../../src/hscaffold/README.md#L103) | +16 | −7 |
| [`src/hscaffold/commands/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/commands/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +10 | −10 |
| [`src/hscaffold/commands/.graphify/graph.svg`](../../../src/hscaffold/commands/.graphify/graph.svg) | Modified | 🔄 generated | +494 | −410 |
| [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) | Modified | [41-42](../../../src/hscaffold/commands/README.md#L41), [50-51](../../../src/hscaffold/commands/README.md#L50), [63-67](../../../src/hscaffold/commands/README.md#L63), [80-83](../../../src/hscaffold/commands/README.md#L80), [89-90](../../../src/hscaffold/commands/README.md#L89), [96-99](../../../src/hscaffold/commands/README.md#L96), [103-105](../../../src/hscaffold/commands/README.md#L103), [144](../../../src/hscaffold/commands/README.md#L144), [147-148](../../../src/hscaffold/commands/README.md#L147), [164-167](../../../src/hscaffold/commands/README.md#L164) | +29 | −6 |
| [`src/hscaffold/commands/hscaffold_command.py`](../../../src/hscaffold/commands/hscaffold_command.py) | Modified | [4](../../../src/hscaffold/commands/hscaffold_command.py#L4), [13-15](../../../src/hscaffold/commands/hscaffold_command.py#L13), [42](../../../src/hscaffold/commands/hscaffold_command.py#L42), [44-46](../../../src/hscaffold/commands/hscaffold_command.py#L44), [60](../../../src/hscaffold/commands/hscaffold_command.py#L60), [62-64](../../../src/hscaffold/commands/hscaffold_command.py#L62), [85-96](../../../src/hscaffold/commands/hscaffold_command.py#L85) | +24 | −10 |
| [`src/hscaffold/commands/package_version.py`](../../../src/hscaffold/commands/package_version.py) | Modified | [27-29](../../../src/hscaffold/commands/package_version.py#L27) | +3 | −3 |
| [`src/hscaffold/exceptions/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/exceptions/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +56 | −0 |
| [`src/hscaffold/exceptions/.graphify/graph.svg`](../../../src/hscaffold/exceptions/.graphify/graph.svg) | Added | 🔄 generated | +565 | −0 |
| [`src/hscaffold/exceptions/README.md`](../../../src/hscaffold/exceptions/README.md) | Added | [1-164](../../../src/hscaffold/exceptions/README.md#L1) | +164 | −0 |
| [`src/hscaffold/exceptions/__init__.py`](../../../src/hscaffold/exceptions/__init__.py) | Added | [1-5](../../../src/hscaffold/exceptions/__init__.py#L1) | +5 | −0 |
| [`src/hscaffold/exceptions/base_exceptions.py`](../../../src/hscaffold/exceptions/base_exceptions.py) | Added | [1-72](../../../src/hscaffold/exceptions/base_exceptions.py#L1) | +72 | −0 |
| [`src/hscaffold/exceptions/enums.py`](../../../src/hscaffold/exceptions/enums.py) | Added | [1-19](../../../src/hscaffold/exceptions/enums.py#L1) | +19 | −0 |
| [`src/hscaffold/terminal/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/terminal/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +30 | −12 |
| [`src/hscaffold/terminal/.graphify/graph.svg`](../../../src/hscaffold/terminal/.graphify/graph.svg) | Modified | 🔄 generated | +1184 | −154 |
| [`src/hscaffold/terminal/README.md`](../../../src/hscaffold/terminal/README.md) | Modified | [12-13](../../../src/hscaffold/terminal/README.md#L12), [17-21](../../../src/hscaffold/terminal/README.md#L17), [36-39](../../../src/hscaffold/terminal/README.md#L36), [44-47](../../../src/hscaffold/terminal/README.md#L44), [53-64](../../../src/hscaffold/terminal/README.md#L53), [73-80](../../../src/hscaffold/terminal/README.md#L73), [83-99](../../../src/hscaffold/terminal/README.md#L83), [107-108](../../../src/hscaffold/terminal/README.md#L107), [120-122](../../../src/hscaffold/terminal/README.md#L120), [130](../../../src/hscaffold/terminal/README.md#L130), [133-134](../../../src/hscaffold/terminal/README.md#L133), [145-147](../../../src/hscaffold/terminal/README.md#L145), [149](../../../src/hscaffold/terminal/README.md#L149) | +64 | −22 |
| [`src/hscaffold/terminal/error_report.py`](../../../src/hscaffold/terminal/error_report.py) | Added | [1-68](../../../src/hscaffold/terminal/error_report.py#L1) | +68 | −0 |
| [`src/hscaffold/terminal/log_setup.py`](../../../src/hscaffold/terminal/log_setup.py) | Added | [1-123](../../../src/hscaffold/terminal/log_setup.py#L1) | +123 | −0 |
| [`src/hscaffold/terminal/secret_mask.py`](../../../src/hscaffold/terminal/secret_mask.py) | Added | [1-85](../../../src/hscaffold/terminal/secret_mask.py#L1) | +85 | −0 |
| [`src/hscaffold/terminal/version_flag.py`](../../../src/hscaffold/terminal/version_flag.py) | Modified | [30-32](../../../src/hscaffold/terminal/version_flag.py#L30) | +3 | −3 |
| [`tests/commands/test_log_levels.py`](../../../tests/commands/test_log_levels.py) | Added | [1-78](../../../tests/commands/test_log_levels.py#L1) | +78 | −0 |
| [`tests/exceptions/test_base_exceptions.py`](../../../tests/exceptions/test_base_exceptions.py) | Added | [1-65](../../../tests/exceptions/test_base_exceptions.py#L1) | +65 | −0 |
| [`tests/exceptions/test_enums.py`](../../../tests/exceptions/test_enums.py) | Added | [1-22](../../../tests/exceptions/test_enums.py#L1) | +22 | −0 |
| [`tests/exceptions/test_exception_catalog.py`](../../../tests/exceptions/test_exception_catalog.py) | Added | [1-69](../../../tests/exceptions/test_exception_catalog.py#L1) | +69 | −0 |
| [`tests/terminal/test_error_report.py`](../../../tests/terminal/test_error_report.py) | Added | [1-79](../../../tests/terminal/test_error_report.py#L1) | +79 | −0 |
| [`tests/terminal/test_log_setup.py`](../../../tests/terminal/test_log_setup.py) | Added | [1-128](../../../tests/terminal/test_log_setup.py#L1) | +128 | −0 |
| [`tests/terminal/test_secret_mask.py`](../../../tests/terminal/test_secret_mask.py) | Added | [1-113](../../../tests/terminal/test_secret_mask.py#L1) | +113 | −0 |
| **28 files** | | | **+6081** | **−1568** |
<!-- /changes -->

- [`src/hscaffold/exceptions/`](../../../src/hscaffold/exceptions/__init__.py): new package, with `ExitCode` ([`enums.py:8-14`](../../../src/hscaffold/exceptions/enums.py#L8-L14)) and the three roots ([`base_exceptions.py:10-72`](../../../src/hscaffold/exceptions/base_exceptions.py#L10-L72)). Its [README](../../../src/hscaffold/exceptions/README.md) and graph are new.
- [`src/hscaffold/terminal/secret_mask.py`](../../../src/hscaffold/terminal/secret_mask.py), [`log_setup.py`](../../../src/hscaffold/terminal/log_setup.py) and [`error_report.py`](../../../src/hscaffold/terminal/error_report.py): the three classes of the mechanism above.
- [`src/hscaffold/commands/hscaffold_command.py`](../../../src/hscaffold/commands/hscaffold_command.py), lines [`83-96`](../../../src/hscaffold/commands/hscaffold_command.py#L83-L96): `main` wires them, with no logic of its own.
- READMEs: [commands](../../../src/hscaffold/commands/README.md) (exit codes and log level, extended flowchart), [terminal](../../../src/hscaffold/terminal/README.md) (the entry now wires the set-up) and [package](../../../src/hscaffold/README.md) (status, diagram, structure), with their redrawn graphs.
- Tests: [`tests/exceptions/`](../../../tests/exceptions/test_exception_catalog.py) (bases, enum, catalogue of every SE class), [`test_secret_mask.py`](../../../tests/terminal/test_secret_mask.py), [`test_log_setup.py`](../../../tests/terminal/test_log_setup.py), [`test_error_report.py`](../../../tests/terminal/test_error_report.py) and [`test_log_levels.py`](../../../tests/commands/test_log_levels.py) (child processes of the installed command, stdout at DEBUG and ERROR).

## 🧪 How to test it

```bash
uv run pytest tests/exceptions tests/terminal tests/commands -n 2
HSCAFFOLD_LOG_LEVEL=DEBUG uv run hscaffold --version
uv run mypy src tests
```

The second command prints debug lines on stderr and the version alone on stdout.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 364 passed.
- [mypy](tests-evidences/mypy.txt): no issues found in 108 source files.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [Onto develop](tests-evidences/onto-develop.txt), [ticket refs](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) | The "How it works" steps number two items as 4, and the guard step sits between the application and the callback. Renumber, and move the guard step next to step 2. |
| [`src/hscaffold/terminal/secret_mask.py`](../../../src/hscaffold/terminal/secret_mask.py), [`tests/terminal/test_secret_mask.py`](../../../tests/terminal/test_secret_mask.py) | `filter` calls `record.getMessage()` outside the handler's error handling, so a log call with mismatched arguments would raise into the caller. Catch `(TypeError, ValueError)`, keep the raw `msg` masked, and add a test. |
| [`src/hscaffold/terminal/error_report.py`](../../../src/hscaffold/terminal/error_report.py) | `write` logs a reported SE failure at INFO only. Consider WARNING or ERROR, still with the type name and exit code only. |
| [`tests/exceptions/test_base_exceptions.py`](../../../tests/exceptions/test_base_exceptions.py), [`test_enums.py`](../../../tests/exceptions/test_enums.py), [`test_exception_catalog.py`](../../../tests/exceptions/test_exception_catalog.py) | Remove the import group comments, as in the other test files of the ticket. |
| [`tests/commands/test_log_levels.py`](../../../tests/commands/test_log_levels.py) | Exit codes 1 and 2 for an SE exception are proved only at the `ErrorReport` level, as no command raises one yet. When T0.06 or T0.07 does, add a console-script test of the exit code, the two stderr lines and an empty stdout. |
| [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) | In the diagram, the edge `errors -->\|raises and maps\| exceptions` should read "catches and maps": `ErrorReport` catches `SEException` ([`error_report.py:63-66`](../../../src/hscaffold/terminal/error_report.py#L63-L66)). |
