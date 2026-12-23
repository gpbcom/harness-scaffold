# 🎫 T1.04: Drift check of hand-edited files

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Compares each managed file of a scope with the hash the manifest holds, and lists the files edited by hand, missing or unreadable.
- Ignores line endings and a leading byte order mark, so a CRLF or BOM copy of an unchanged file is no drift.
- Gives a report whose exit code is non-zero when anything drifted, and prints only `No drift.` when nothing did.
- Writes nothing, opens no network connection and reads no credential. The overrides folder is never read.

## 🏗️ How it works

1. **Hash a file in chunks:** `ContentDigest.of_file` reads 64 KiB at a time, removes the byte order mark from the first chunk only, carries a trailing CR to the next chunk so a split CRLF is one line ending, and gives the same digest as `of`, in [`src/hscaffold/managed/digests/digest.py:67`](../../../src/hscaffold/managed/digests/digest.py#L67). `normalise` ([`digest.py:43`](../../../src/hscaffold/managed/digests/digest.py#L43)) is the rule `of` applies to whole bytes.
2. **Walk the manifest's paths:** `DriftCheck.check` goes through the expected paths in sorted order and asks `_finding` about each, in [`src/hscaffold/managed/drift/drift_check.py:82`](../../../src/hscaffold/managed/drift/drift_check.py#L82). Only listed files are read.
3. **Classify one file:** `_finding` reports MISSING when the file does not exist ([`drift_check.py:65`](../../../src/hscaffold/managed/drift/drift_check.py#L65)) or vanishes during the read ([`drift_check.py:69`](../../../src/hscaffold/managed/drift/drift_check.py#L69)), UNREADABLE with the system's reason on any other `OSError` ([`drift_check.py:71`](../../../src/hscaffold/managed/drift/drift_check.py#L71)), and DRIFTED when the digest differs ([`drift_check.py:74`](../../../src/hscaffold/managed/drift/drift_check.py#L74)).
4. **Build the report:** one summary line is logged, then `DriftReport(findings=...)` ([`drift_check.py:93-101`](../../../src/hscaffold/managed/drift/drift_check.py#L93-L101)). The model refuses two findings for one path and sorts them in [`src/hscaffold/models/managed/drift/reports/drift_report.py:32`](../../../src/hscaffold/models/managed/drift/reports/drift_report.py#L32).
5. **Validate each finding:** `DriftFinding` checks `path`, `state` and `detail` with their own exceptions, in [`src/hscaffold/models/managed/drift/findings/drift_finding.py:54-110`](../../../src/hscaffold/models/managed/drift/findings/drift_finding.py#L54-L110). The three states are in [`enums.py:8`](../../../src/hscaffold/models/managed/drift/findings/enums.py#L8).
6. **Exit status:** `is_clean` ([`drift_report.py:68`](../../../src/hscaffold/models/managed/drift/reports/drift_report.py#L68)) and `exit_code` ([`drift_report.py:77`](../../../src/hscaffold/models/managed/drift/reports/drift_report.py#L77)) give `ExitCode.SUCCESS` or `ExitCode.FAILURE`.
7. **Print it:** `DriftReportPrinter.show` writes `No drift.` alone for a clean report ([`drift_report_printer.py:62`](../../../src/hscaffold/managed/drift/drift_report_printer.py#L62)), else a FAILED line and a next-step fix line per finding from `REASONS` and `FIXES` ([`drift_report_printer.py:26-35`](../../../src/hscaffold/managed/drift/drift_report_printer.py#L26-L35), [`:66-71`](../../../src/hscaffold/managed/drift/drift_report_printer.py#L66-L71)).

```mermaid
flowchart LR
    M[expected paths] --> C[DriftCheck.check]
    C --> F[_finding per file]
    F --> D[ContentDigest.of_file]
    F --> R[DriftReport]
    R --> P[DriftReportPrinter.show]
    R --> E[exit_code]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md) | Modified | [22-24](../../../src/hscaffold/managed/README.md#L22), [53](../../../src/hscaffold/managed/README.md#L53), [71-73](../../../src/hscaffold/managed/README.md#L71), [114-123](../../../src/hscaffold/managed/README.md#L114), [283-309](../../../src/hscaffold/managed/README.md#L283), [332-337](../../../src/hscaffold/managed/README.md#L332), [353-356](../../../src/hscaffold/managed/README.md#L353) | +54 | −7 |
| [`src/hscaffold/managed/digests/digest.py`](../../../src/hscaffold/managed/digests/digest.py) | Modified | [5-7](../../../src/hscaffold/managed/digests/digest.py#L5), [16-18](../../../src/hscaffold/managed/digests/digest.py#L16), [23](../../../src/hscaffold/managed/digests/digest.py#L23), [28-29](../../../src/hscaffold/managed/digests/digest.py#L28), [31-37](../../../src/hscaffold/managed/digests/digest.py#L31), [43-53](../../../src/hscaffold/managed/digests/digest.py#L43), [63-98](../../../src/hscaffold/managed/digests/digest.py#L63) | +63 | −4 |
| [`src/hscaffold/managed/drift/__init__.py`](../../../src/hscaffold/managed/drift/__init__.py) | Added | [1](../../../src/hscaffold/managed/drift/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/managed/drift/drift_check.py`](../../../src/hscaffold/managed/drift/drift_check.py) | Added | [1-101](../../../src/hscaffold/managed/drift/drift_check.py#L1) | +101 | −0 |
| [`src/hscaffold/managed/drift/drift_report_printer.py`](../../../src/hscaffold/managed/drift/drift_report_printer.py) | Added | [1-72](../../../src/hscaffold/managed/drift/drift_report_printer.py#L1) | +72 | −0 |
| [`src/hscaffold/models/managed/README.md`](../../../src/hscaffold/models/managed/README.md) | Modified | [22-24](../../../src/hscaffold/models/managed/README.md#L22), [40](../../../src/hscaffold/models/managed/README.md#L40), [51](../../../src/hscaffold/models/managed/README.md#L51), [54-55](../../../src/hscaffold/models/managed/README.md#L54), [68-70](../../../src/hscaffold/models/managed/README.md#L68), [91-98](../../../src/hscaffold/models/managed/README.md#L91), [270-304](../../../src/hscaffold/models/managed/README.md#L270), [339-348](../../../src/hscaffold/models/managed/README.md#L339) | +63 | −9 |
| [`src/hscaffold/models/managed/drift/__init__.py`](../../../src/hscaffold/models/managed/drift/__init__.py) | Added | [1](../../../src/hscaffold/models/managed/drift/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/managed/drift/findings/__init__.py`](../../../src/hscaffold/models/managed/drift/findings/__init__.py) | Added | [1](../../../src/hscaffold/models/managed/drift/findings/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/managed/drift/findings/drift_finding.py`](../../../src/hscaffold/models/managed/drift/findings/drift_finding.py) | Added | [1-110](../../../src/hscaffold/models/managed/drift/findings/drift_finding.py#L1) | +110 | −0 |
| [`src/hscaffold/models/managed/drift/findings/enums.py`](../../../src/hscaffold/models/managed/drift/findings/enums.py) | Added | [1-19](../../../src/hscaffold/models/managed/drift/findings/enums.py#L1) | +19 | −0 |
| [`src/hscaffold/models/managed/drift/findings/exceptions/__init__.py`](../../../src/hscaffold/models/managed/drift/findings/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/managed/drift/findings/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/managed/drift/findings/exceptions/drift_finding_exceptions.py`](../../../src/hscaffold/models/managed/drift/findings/exceptions/drift_finding_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/managed/drift/findings/exceptions/drift_finding_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/managed/drift/reports/__init__.py`](../../../src/hscaffold/models/managed/drift/reports/__init__.py) | Added | [1](../../../src/hscaffold/models/managed/drift/reports/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/managed/drift/reports/drift_report.py`](../../../src/hscaffold/models/managed/drift/reports/drift_report.py) | Added | [1-84](../../../src/hscaffold/models/managed/drift/reports/drift_report.py#L1) | +84 | −0 |
| [`src/hscaffold/models/managed/drift/reports/exceptions/__init__.py`](../../../src/hscaffold/models/managed/drift/reports/exceptions/__init__.py) | Added | [1-11](../../../src/hscaffold/models/managed/drift/reports/exceptions/__init__.py#L1) | +11 | −0 |
| [`src/hscaffold/models/managed/drift/reports/exceptions/drift_report_exceptions.py`](../../../src/hscaffold/models/managed/drift/reports/exceptions/drift_report_exceptions.py) | Added | [1-11](../../../src/hscaffold/models/managed/drift/reports/exceptions/drift_report_exceptions.py#L1) | +11 | −0 |
| [`tests/managed/digests/test_digest.py`](../../../tests/managed/digests/test_digest.py) | Modified | [6-7](../../../tests/managed/digests/test_digest.py#L6), [37-114](../../../tests/managed/digests/test_digest.py#L37) | +80 | −0 |
| [`tests/managed/drift/conftest.py`](../../../tests/managed/drift/conftest.py) | Added | [1-60](../../../tests/managed/drift/conftest.py#L1) | +60 | −0 |
| [`tests/managed/drift/test_drift_check.py`](../../../tests/managed/drift/test_drift_check.py) | Added | [1-108](../../../tests/managed/drift/test_drift_check.py#L1) | +108 | −0 |
| [`tests/managed/drift/test_drift_report_printer.py`](../../../tests/managed/drift/test_drift_report_printer.py) | Added | [1-76](../../../tests/managed/drift/test_drift_report_printer.py#L1) | +76 | −0 |
| [`tests/models/managed/drift/findings/test_drift_finding.py`](../../../tests/models/managed/drift/findings/test_drift_finding.py) | Added | [1-93](../../../tests/models/managed/drift/findings/test_drift_finding.py#L1) | +93 | −0 |
| [`tests/models/managed/drift/findings/test_enums.py`](../../../tests/models/managed/drift/findings/test_enums.py) | Added | [1-37](../../../tests/models/managed/drift/findings/test_enums.py#L1) | +37 | −0 |
| [`tests/models/managed/drift/reports/test_drift_report.py`](../../../tests/models/managed/drift/reports/test_drift_report.py) | Added | [1-90](../../../tests/models/managed/drift/reports/test_drift_report.py#L1) | +90 | −0 |
| **23 files** | | | **+1170** | **−20** |
<!-- /changes -->

- [`src/hscaffold/managed/digests/digest.py`](../../../src/hscaffold/managed/digests/digest.py), lines [`43-52`](../../../src/hscaffold/managed/digests/digest.py#L43-L52) and [`67-98`](../../../src/hscaffold/managed/digests/digest.py#L67-L98): `normalise` and the chunked `of_file`. Its tests are in [`tests/managed/digests/test_digest.py`](../../../tests/managed/digests/test_digest.py).
- [`src/hscaffold/managed/drift/drift_check.py`](../../../src/hscaffold/managed/drift/drift_check.py) and [`__init__.py`](../../../src/hscaffold/managed/drift/__init__.py): the check. Tested in [`tests/managed/drift/test_drift_check.py`](../../../tests/managed/drift/test_drift_check.py) with [`conftest.py`](../../../tests/managed/drift/conftest.py).
- [`src/hscaffold/managed/drift/drift_report_printer.py`](../../../src/hscaffold/managed/drift/drift_report_printer.py): the printer, in the wording of the S-F3-02 mock-up. Tested in [`tests/managed/drift/test_drift_report_printer.py`](../../../tests/managed/drift/test_drift_report_printer.py) with [`conftest.py`](../../../tests/managed/drift/conftest.py).
- [`src/hscaffold/models/managed/drift/`](../../../src/hscaffold/models/managed/drift/findings/drift_finding.py): `DriftFinding`, [`DriftState`](../../../src/hscaffold/models/managed/drift/findings/enums.py) and [its exceptions](../../../src/hscaffold/models/managed/drift/findings/exceptions/drift_finding_exceptions.py). Tests: [`test_drift_finding.py`](../../../tests/models/managed/drift/findings/test_drift_finding.py), [`test_enums.py`](../../../tests/models/managed/drift/findings/test_enums.py).
- [`src/hscaffold/models/managed/drift/`](../../../src/hscaffold/models/managed/drift/reports/drift_report.py): `DriftReport` and [its exceptions](../../../src/hscaffold/models/managed/drift/reports/exceptions/drift_report_exceptions.py). Test: [`test_drift_report.py`](../../../tests/models/managed/drift/reports/test_drift_report.py).
- [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md) and [`src/hscaffold/models/managed/README.md`](../../../src/hscaffold/models/managed/README.md): edited in place to describe the drift check, with a flowchart and a redrawn graph (TKT-29).

## 🧪 How to test it

```bash
uv run pytest tests/managed tests/models/managed -n 2
uv run pytest tests/conventions -n 2
uv run ruff check src tests && uv run mypy src
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 2335 passed, 10 skipped.
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt) and [mypy](tests-evidences/mypy.txt): clean.
- [Merged onto develop](tests-evidences/onto-develop.txt), [ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

- Exit codes are Proposed in UC-F3-04: only non-zero on drift is required, and exit code 2 for a missing manifest is out of scope.
- NFR-PERF-02 and the platforms page do not gate the ticket: files are read in chunks and paths are split on `/`.
- The command line (`doctor --drift-only`) is T1.10's: this ticket delivers a class with an exit status.
- K01: the test imports `SEInvalidModelException` to check the hierarchy, and `None` is refused for `path` and `state`.
- K02: bad values go through `model_validate({'findings': value})`; a finding and a dict with the same path count as a duplicate; a dict item with an empty path raises `SEDriftFindingInvalidPath` unchanged.
- K03: T1.02's digest tests are kept and the new ones join the same class; the new tests first failed on missing attributes; the default logger name is the module's name.
- K04: the read-only snapshot includes the mtime of the temporary root; tests read only findings, state, path, detail and exit_code; `DriftScope` is imported from conftest.
- K05: the report sorts its findings itself, so the several-findings test passes them unsorted; models are built with keyword arguments.
- K06: `models/managed/__init__.py` is left unchanged.
- K07: non-list input, wrong item types and duplicate paths raise one exception with one message.
- K08: the `ALGORITHM` ClassVar is kept; `of()` logs only the byte count, never content.
- K09: a file that disappears between `exists()` and the read, or a broken symlink, is reported as missing.
- K10: the `drift` `__init__.py` is empty and a clean report is detected with `is_clean`.
- K11/K12: the READMEs are edited in place and the T1.01 to T1.03 content is kept; the exit code is described as 0 when clean and 1 otherwise, with no `SEDrift` exception claimed; the managed graph was redrawn; the README does not say which ticket runs the check.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/managed/drift/drift_check.py:65`](../../../src/hscaffold/managed/drift/drift_check.py#L65), [`tests/managed/drift/test_drift_check.py`](../../../tests/managed/drift/test_drift_check.py) | `exists()` returns False for any OSError on Python 3.13, so a file under an unreadable parent folder is MISSING with the fix "Run hscaffold upgrade", not UNREADABLE. The run still exits non-zero. Drop the pre-check, keep the `FileNotFoundError` branch (and treat `NotADirectoryError` as MISSING), and add a test with a parent folder without permissions (skipped as root). |
| [`src/hscaffold/managed/drift/drift_check.py`](../../../src/hscaffold/managed/drift/drift_check.py), [`tests/managed/drift/test_drift_check.py`](../../../tests/managed/drift/test_drift_check.py) | `DriftCheck` takes a raw `Mapping[str, str]` and the tests hash by hand. Add a full-flow test (Generation, ManifestFile, DriftCheck), and optionally build the check from a `Manifest`, which already checks that paths stay inside root. |
| [`src/hscaffold/README.md`](../../../src/hscaffold/README.md), [`src/hscaffold/models/README.md`](../../../src/hscaffold/models/README.md), [`src/hscaffold/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/.graphify/GRAPH_REPORT.md), [`graph.svg`](../../../src/hscaffold/.graphify/graph.svg), [`models/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/models/.graphify/GRAPH_REPORT.md), [`models/.graphify/graph.svg`](../../../src/hscaffold/models/.graphify/graph.svg) | [`src/hscaffold/README.md:104`](../../../src/hscaffold/README.md#L104) and [`:134`](../../../src/hscaffold/README.md#L134) still say the manifest, overrides and drift check come later. The parent graphs were redrawn but are outside the plan: update the READMEs and claim the graph files, or restore them. |
| [`src/hscaffold/models/managed/README.md`](../../../src/hscaffold/models/managed/README.md) | The status line "run by the tickets that use these models" is vague: say `DriftCheck` (T1.04) builds the models and `doctor` (T1.10) runs the check. |
| [`tests/managed/drift/conftest.py`](../../../tests/managed/drift/conftest.py), [`tests/managed/drift/test_drift_check.py`](../../../tests/managed/drift/test_drift_check.py) | Move the `DriftScope` NamedTuple to `tests/managed/drift/helpers.py` so pytest does not load conftest twice. |
| [`tests/conventions/scanners/style/encoding_scanner.py`](../../../tests/conventions/scanners/style/encoding_scanner.py), [`src/hscaffold/managed/digests/digest.py:84`](../../../src/hscaffold/managed/digests/digest.py#L84) | `digest.py` calls the builtin `open(path, "rb")` only to pass the file-encoding scanner. Teach the scanner `Path.open` modes, then use `path.open("rb")`. |
| [`src/hscaffold/managed/digests/digest.py:97`](../../../src/hscaffold/managed/digests/digest.py#L97) | `of_file` logs at INFO once per file: lower it to DEBUG. |
