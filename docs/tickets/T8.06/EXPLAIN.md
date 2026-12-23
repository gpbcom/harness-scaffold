# 🎫 T8.06: Reports and bugs filed through the project-management adapter

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Writes the report of one judged run of the QA fleet: release status, personas, findings, coverage, filed items with their replay commands, and cost by stage and model.
- Files each bug, usability issue and ambiguity once per fingerprint, through the project-management adapter, or to a folder of files when there is no tool or on a dry run.
- Redacts tokens, cookies, authorisation headers and passwords from what it sends, refuses a bug with no specification citation, and files at most 50 new items per run by default.
- Stops the filing without losing the report when the tool stops answering, so that a later run files the rest.
- Gives the next tickets a run object and its factory. No command calls them yet.

## 🏗️ How it works

```mermaid
sequenceDiagram
    participant Run as QaReportRun
    participant Filing as BugFiling
    participant Ledger as BugLedger
    participant Sink as BugSink
    Run->>Run: read the verdict, choose the sink
    Run->>Filing: file(findings)
    Filing->>Sink: check()
    loop each fingerprint
        Filing->>Ledger: read
        Filing->>Sink: closed(remote), for a known item
    end
    loop each new report, most severe first
        Filing->>Sink: file (redacted), up to the cap
        Filing->>Ledger: write
    end
    Filing-->>Run: FilingSummary
    Run->>Run: render and write the report
```

1. **Build the run:** the factory passes on a given adapter, or looks up the configured one unless the run is dry or no tool is set, in [`src/hscaffold/module/qa/report/run/factory/factory.py:75-86`](../../../src/hscaffold/module/qa/report/run/factory/factory.py#L75-L86).
2. **Initialise:** the run reads the verdict through the fleet contract and refuses a missing or invalid file, in [`src/hscaffold/module/qa/report/run/run.py:95-114`](../../../src/hscaffold/module/qa/report/run/run.py#L95-L114), then chooses the file sink for a dry run or no tool and the tool sink otherwise, in [`src/hscaffold/module/qa/report/run/run.py:116-128`](../../../src/hscaffold/module/qa/report/run/run.py#L116-L128).
3. **Run:** an aborted run files nothing. Any other run builds a filing and hands it the findings, in [`src/hscaffold/module/qa/report/run/run.py:153-166`](../../../src/hscaffold/module/qa/report/run/run.py#L153-L166).
4. **Check the sink:** a sink that is neither of the two classes is refused before anything happens, and the tool sink checks the adapter's credential, in [`src/hscaffold/module/qa/bug/filing/filing.py:99-112`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L99-L112) and [`src/hscaffold/module/qa/bug/sink/tool/tool.py:133-147`](../../../src/hscaffold/module/qa/bug/sink/tool/tool.py#L133-L147).
5. **Read the findings:** each becomes a bug report. Findings with one fingerprint are merged, one occurrence per run. A refused finding is listed as unclassified by fingerprint or position and error class, never by its text, in [`src/hscaffold/module/qa/bug/filing/filing.py:149-172`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L149-L172).
6. **Settle what is already known:** test defects and not-yet-delivered findings are not filed. For a fingerprint in the ledger, won't fix and duplicate are left alone, a closed item (in the ledger or in the tool) is recorded as reopened, anything else filed earlier is seen again, and a report never filed goes back to the new ones, in [`src/hscaffold/module/qa/bug/filing/filing.py:211-244`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L211-L244) and [`src/hscaffold/module/qa/bug/filing/filing.py:246-283`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L246-L283). Nothing is written to the tool for a known item.
7. **Rank and file the new ones:** by severity, then impact, then fingerprint, in [`src/hscaffold/module/qa/bug/filing/filing.py:285-298`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L285-L298). Past the cap they are held. Each report is written to the ledger right after its item is filed, in [`src/hscaffold/module/qa/bug/filing/filing.py:344-370`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L344-L370).
8. **Redact and send:** the local text evidence is read and redacted (a link outside the run folder or a repeated file name is left out), then the title and body are redacted, in [`src/hscaffold/module/qa/bug/filing/filing.py:300-327`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L300-L327) and [`src/hscaffold/module/qa/bug/filing/filing.py:329-342`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L329-L342). The redaction itself is in [`src/hscaffold/module/qa/bug/redaction/redaction.py:54-95`](../../../src/hscaffold/module/qa/bug/redaction/redaction.py#L54-L95).
9. **Retry the tool:** reading an item and filing one are tried three times with a growing delay. A refused credential is raised at once, in [`src/hscaffold/module/qa/bug/sink/tool/tool.py:87-119`](../../../src/hscaffold/module/qa/bug/sink/tool/tool.py#L87-L119). When the tries run out, the filing is marked interrupted and the tool is not called again in this run, in [`src/hscaffold/module/qa/bug/filing/filing.py:270-275`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L270-L275) and [`src/hscaffold/module/qa/bug/filing/filing.py:361-366`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L361-L366).
10. **Summarise and report:** the entries are sorted by fingerprint into a summary, in [`src/hscaffold/module/qa/bug/filing/filing.py:389-407`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L389-L407). The text is rendered in [`src/hscaffold/module/qa/report/text/text.py:284-313`](../../../src/hscaffold/module/qa/report/text/text.py#L284-L313) and written byte for byte as the report file of the run folder in [`src/hscaffold/module/qa/report/file/file.py:48-75`](../../../src/hscaffold/module/qa/report/file/file.py#L48-L75).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/model/module/qa/README.md`](../../../src/hscaffold/model/module/qa/README.md) | Modified | [24](../../../src/hscaffold/model/module/qa/README.md#L24), [50](../../../src/hscaffold/model/module/qa/README.md#L50), [227-235](../../../src/hscaffold/model/module/qa/README.md#L227), [334](../../../src/hscaffold/model/module/qa/README.md#L334) | +12 | −2 |
| [`src/hscaffold/model/module/qa/bug/filing/__init__.py`](../../../src/hscaffold/model/module/qa/bug/filing/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/bug/filing/entry/__init__.py`](../../../src/hscaffold/model/module/qa/bug/filing/entry/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/bug/filing/entry/entry.py`](../../../src/hscaffold/model/module/qa/bug/filing/entry/entry.py) | Added | [1-226](../../../src/hscaffold/model/module/qa/bug/filing/entry/entry.py#L1) | +226 | −0 |
| [`src/hscaffold/model/module/qa/bug/filing/entry/exception/__init__.py`](../../../src/hscaffold/model/module/qa/bug/filing/entry/exception/__init__.py) | Added | [1-27](../../../src/hscaffold/model/module/qa/bug/filing/entry/exception/__init__.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/qa/bug/filing/entry/exception/filing_entry_exceptions.py`](../../../src/hscaffold/model/module/qa/bug/filing/entry/exception/filing_entry_exceptions.py) | Added | [1-43](../../../src/hscaffold/model/module/qa/bug/filing/entry/exception/filing_entry_exceptions.py#L1) | +43 | −0 |
| [`src/hscaffold/model/module/qa/bug/filing/enums.py`](../../../src/hscaffold/model/module/qa/bug/filing/enums.py) | Added | [1-42](../../../src/hscaffold/model/module/qa/bug/filing/enums.py#L1) | +42 | −0 |
| [`src/hscaffold/model/module/qa/bug/filing/summary/__init__.py`](../../../src/hscaffold/model/module/qa/bug/filing/summary/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/bug/filing/summary/exception/__init__.py`](../../../src/hscaffold/model/module/qa/bug/filing/summary/exception/__init__.py) | Added | [1-29](../../../src/hscaffold/model/module/qa/bug/filing/summary/exception/__init__.py#L1) | +29 | −0 |
| [`src/hscaffold/model/module/qa/bug/filing/summary/exception/filing_summary_exceptions.py`](../../../src/hscaffold/model/module/qa/bug/filing/summary/exception/filing_summary_exceptions.py) | Added | [1-47](../../../src/hscaffold/model/module/qa/bug/filing/summary/exception/filing_summary_exceptions.py#L1) | +47 | −0 |
| [`src/hscaffold/model/module/qa/bug/filing/summary/summary.py`](../../../src/hscaffold/model/module/qa/bug/filing/summary/summary.py) | Added | [1-263](../../../src/hscaffold/model/module/qa/bug/filing/summary/summary.py#L1) | +263 | −0 |
| [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) | Modified | [20](../../../src/hscaffold/module/qa/README.md#L20), [29-30](../../../src/hscaffold/module/qa/README.md#L29), [74](../../../src/hscaffold/module/qa/README.md#L74), [115-118](../../../src/hscaffold/module/qa/README.md#L115), [134-135](../../../src/hscaffold/module/qa/README.md#L134), [567-630](../../../src/hscaffold/module/qa/README.md#L567), [707-719](../../../src/hscaffold/module/qa/README.md#L707) | +87 | −6 |
| [`src/hscaffold/module/qa/bug/__init__.py`](../../../src/hscaffold/module/qa/bug/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/bug/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/bug/body/__init__.py`](../../../src/hscaffold/module/qa/bug/body/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/bug/body/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/bug/body/body.py`](../../../src/hscaffold/module/qa/bug/body/body.py) | Added | [1-103](../../../src/hscaffold/module/qa/bug/body/body.py#L1) | +103 | −0 |
| [`src/hscaffold/module/qa/bug/exception/__init__.py`](../../../src/hscaffold/module/qa/bug/exception/__init__.py) | Added | [1-23](../../../src/hscaffold/module/qa/bug/exception/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/module/qa/bug/exception/bug_errors.py`](../../../src/hscaffold/module/qa/bug/exception/bug_errors.py) | Added | [1-88](../../../src/hscaffold/module/qa/bug/exception/bug_errors.py#L1) | +88 | −0 |
| [`src/hscaffold/module/qa/bug/filing/__init__.py`](../../../src/hscaffold/module/qa/bug/filing/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/bug/filing/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/bug/filing/filing.py`](../../../src/hscaffold/module/qa/bug/filing/filing.py) | Added | [1-407](../../../src/hscaffold/module/qa/bug/filing/filing.py#L1) | +407 | −0 |
| [`src/hscaffold/module/qa/bug/fingerprint/__init__.py`](../../../src/hscaffold/module/qa/bug/fingerprint/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/bug/fingerprint/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/bug/fingerprint/fingerprint.py`](../../../src/hscaffold/module/qa/bug/fingerprint/fingerprint.py) | Added | [1-129](../../../src/hscaffold/module/qa/bug/fingerprint/fingerprint.py#L1) | +129 | −0 |
| [`src/hscaffold/module/qa/bug/ledger/__init__.py`](../../../src/hscaffold/module/qa/bug/ledger/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/bug/ledger/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/bug/ledger/ledger.py`](../../../src/hscaffold/module/qa/bug/ledger/ledger.py) | Added | [1-161](../../../src/hscaffold/module/qa/bug/ledger/ledger.py#L1) | +161 | −0 |
| [`src/hscaffold/module/qa/bug/redaction/__init__.py`](../../../src/hscaffold/module/qa/bug/redaction/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/bug/redaction/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/bug/redaction/redaction.py`](../../../src/hscaffold/module/qa/bug/redaction/redaction.py) | Added | [1-95](../../../src/hscaffold/module/qa/bug/redaction/redaction.py#L1) | +95 | −0 |
| [`src/hscaffold/module/qa/bug/sink/__init__.py`](../../../src/hscaffold/module/qa/bug/sink/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/bug/sink/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/bug/sink/file/__init__.py`](../../../src/hscaffold/module/qa/bug/sink/file/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/bug/sink/file/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/bug/sink/file/file.py`](../../../src/hscaffold/module/qa/bug/sink/file/file.py) | Added | [1-113](../../../src/hscaffold/module/qa/bug/sink/file/file.py#L1) | +113 | −0 |
| [`src/hscaffold/module/qa/bug/sink/sink.py`](../../../src/hscaffold/module/qa/bug/sink/sink.py) | Added | [1-63](../../../src/hscaffold/module/qa/bug/sink/sink.py#L1) | +63 | −0 |
| [`src/hscaffold/module/qa/bug/sink/tool/__init__.py`](../../../src/hscaffold/module/qa/bug/sink/tool/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/bug/sink/tool/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/bug/sink/tool/tool.py`](../../../src/hscaffold/module/qa/bug/sink/tool/tool.py) | Added | [1-204](../../../src/hscaffold/module/qa/bug/sink/tool/tool.py#L1) | +204 | −0 |
| [`src/hscaffold/module/qa/report/__init__.py`](../../../src/hscaffold/module/qa/report/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/report/exception/__init__.py`](../../../src/hscaffold/module/qa/report/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/module/qa/report/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/module/qa/report/exception/report_errors.py`](../../../src/hscaffold/module/qa/report/exception/report_errors.py) | Added | [1-38](../../../src/hscaffold/module/qa/report/exception/report_errors.py#L1) | +38 | −0 |
| [`src/hscaffold/module/qa/report/file/__init__.py`](../../../src/hscaffold/module/qa/report/file/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/report/file/file.py`](../../../src/hscaffold/module/qa/report/file/file.py) | Added | [1-75](../../../src/hscaffold/module/qa/report/file/file.py#L1) | +75 | −0 |
| [`src/hscaffold/module/qa/report/run/__init__.py`](../../../src/hscaffold/module/qa/report/run/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/report/run/factory/__init__.py`](../../../src/hscaffold/module/qa/report/run/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/report/run/factory/factory.py`](../../../src/hscaffold/module/qa/report/run/factory/factory.py) | Added | [1-112](../../../src/hscaffold/module/qa/report/run/factory/factory.py#L1) | +112 | −0 |
| [`src/hscaffold/module/qa/report/run/run.py`](../../../src/hscaffold/module/qa/report/run/run.py) | Added | [1-174](../../../src/hscaffold/module/qa/report/run/run.py#L1) | +174 | −0 |
| [`src/hscaffold/module/qa/report/text/__init__.py`](../../../src/hscaffold/module/qa/report/text/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/report/text/text.py`](../../../src/hscaffold/module/qa/report/text/text.py) | Added | [1-313](../../../src/hscaffold/module/qa/report/text/text.py#L1) | +313 | −0 |
| [`tests/model/module/qa/bug/filing/entry/test_entry.py`](../../../tests/model/module/qa/bug/filing/entry/test_entry.py) | Added | [1-156](../../../tests/model/module/qa/bug/filing/entry/test_entry.py#L1) | +156 | −0 |
| [`tests/model/module/qa/bug/filing/summary/test_summary.py`](../../../tests/model/module/qa/bug/filing/summary/test_summary.py) | Added | [1-202](../../../tests/model/module/qa/bug/filing/summary/test_summary.py#L1) | +202 | −0 |
| [`tests/model/module/qa/bug/filing/test_enums.py`](../../../tests/model/module/qa/bug/filing/test_enums.py) | Added | [1-49](../../../tests/model/module/qa/bug/filing/test_enums.py#L1) | +49 | −0 |
| [`tests/module/qa/bug/body/test_body.py`](../../../tests/module/qa/bug/body/test_body.py) | Added | [1-138](../../../tests/module/qa/bug/body/test_body.py#L1) | +138 | −0 |
| [`tests/module/qa/bug/exception/test_bug_errors.py`](../../../tests/module/qa/bug/exception/test_bug_errors.py) | Added | [1-65](../../../tests/module/qa/bug/exception/test_bug_errors.py#L1) | +65 | −0 |
| [`tests/module/qa/bug/filing/conftest.py`](../../../tests/module/qa/bug/filing/conftest.py) | Added | [1-141](../../../tests/module/qa/bug/filing/conftest.py#L1) | +141 | −0 |
| [`tests/module/qa/bug/filing/test_cap.py`](../../../tests/module/qa/bug/filing/test_cap.py) | Added | [1-81](../../../tests/module/qa/bug/filing/test_cap.py#L1) | +81 | −0 |
| [`tests/module/qa/bug/filing/test_item.py`](../../../tests/module/qa/bug/filing/test_item.py) | Added | [1-77](../../../tests/module/qa/bug/filing/test_item.py#L1) | +77 | −0 |
| [`tests/module/qa/bug/filing/test_repeat.py`](../../../tests/module/qa/bug/filing/test_repeat.py) | Added | [1-127](../../../tests/module/qa/bug/filing/test_repeat.py#L1) | +127 | −0 |
| [`tests/module/qa/bug/filing/test_route.py`](../../../tests/module/qa/bug/filing/test_route.py) | Added | [1-151](../../../tests/module/qa/bug/filing/test_route.py#L1) | +151 | −0 |
| [`tests/module/qa/bug/filing/test_secret.py`](../../../tests/module/qa/bug/filing/test_secret.py) | Added | [1-85](../../../tests/module/qa/bug/filing/test_secret.py#L1) | +85 | −0 |
| [`tests/module/qa/bug/fingerprint/test_fingerprint.py`](../../../tests/module/qa/bug/fingerprint/test_fingerprint.py) | Added | [1-106](../../../tests/module/qa/bug/fingerprint/test_fingerprint.py#L1) | +106 | −0 |
| [`tests/module/qa/bug/ledger/test_ledger.py`](../../../tests/module/qa/bug/ledger/test_ledger.py) | Added | [1-164](../../../tests/module/qa/bug/ledger/test_ledger.py#L1) | +164 | −0 |
| [`tests/module/qa/bug/redaction/test_redaction.py`](../../../tests/module/qa/bug/redaction/test_redaction.py) | Added | [1-63](../../../tests/module/qa/bug/redaction/test_redaction.py#L1) | +63 | −0 |
| [`tests/module/qa/bug/sink/file/test_file.py`](../../../tests/module/qa/bug/sink/file/test_file.py) | Added | [1-73](../../../tests/module/qa/bug/sink/file/test_file.py#L1) | +73 | −0 |
| [`tests/module/qa/bug/sink/tool/test_tool.py`](../../../tests/module/qa/bug/sink/tool/test_tool.py) | Added | [1-106](../../../tests/module/qa/bug/sink/tool/test_tool.py#L1) | +106 | −0 |
| [`tests/module/qa/bug/stand_in_tool.py`](../../../tests/module/qa/bug/stand_in_tool.py) | Added | [1-150](../../../tests/module/qa/bug/stand_in_tool.py#L1) | +150 | −0 |
| [`tests/module/qa/report/exception/test_report_errors.py`](../../../tests/module/qa/report/exception/test_report_errors.py) | Added | [1-50](../../../tests/module/qa/report/exception/test_report_errors.py#L1) | +50 | −0 |
| [`tests/module/qa/report/file/test_file.py`](../../../tests/module/qa/report/file/test_file.py) | Added | [1-58](../../../tests/module/qa/report/file/test_file.py#L1) | +58 | −0 |
| [`tests/module/qa/report/run/factory/test_factory.py`](../../../tests/module/qa/report/run/factory/test_factory.py) | Added | [1-69](../../../tests/module/qa/report/run/factory/test_factory.py#L1) | +69 | −0 |
| [`tests/module/qa/report/run/run/conftest.py`](../../../tests/module/qa/report/run/run/conftest.py) | Added | [1-54](../../../tests/module/qa/report/run/run/conftest.py#L1) | +54 | −0 |
| [`tests/module/qa/report/run/run/test_repeat.py`](../../../tests/module/qa/report/run/run/test_repeat.py) | Added | [1-54](../../../tests/module/qa/report/run/run/test_repeat.py#L1) | +54 | −0 |
| [`tests/module/qa/report/run/run/test_run.py`](../../../tests/module/qa/report/run/run/test_run.py) | Added | [1-121](../../../tests/module/qa/report/run/run/test_run.py#L1) | +121 | −0 |
| [`tests/module/qa/report/text/conftest.py`](../../../tests/module/qa/report/text/conftest.py) | Added | [1-178](../../../tests/module/qa/report/text/conftest.py#L1) | +178 | −0 |
| [`tests/module/qa/report/text/test_done.py`](../../../tests/module/qa/report/text/test_done.py) | Added | [1-85](../../../tests/module/qa/report/text/test_done.py#L1) | +85 | −0 |
| [`tests/module/qa/report/text/test_state.py`](../../../tests/module/qa/report/text/test_state.py) | Added | [1-233](../../../tests/module/qa/report/text/test_state.py#L1) | +233 | −0 |
| **68 files** | | | **+5732** | **−8** |
<!-- /changes -->

- [`src/hscaffold/module/qa/bug/filing/filing.py`](../../../src/hscaffold/module/qa/bug/filing/filing.py): the filing flow, lines [`99-370`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L99-L370) for the steps and [`376-407`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L376-L407) for its one public method. The cap default is at line [`55`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L55).
- [`src/hscaffold/module/qa/bug/sink/sink.py`](../../../src/hscaffold/module/qa/bug/sink/sink.py), [`src/hscaffold/module/qa/bug/sink/tool/tool.py`](../../../src/hscaffold/module/qa/bug/sink/tool/tool.py) and [`src/hscaffold/module/qa/bug/sink/file/file.py`](../../../src/hscaffold/module/qa/bug/sink/file/file.py): the sink interface (lines [`12-63`](../../../src/hscaffold/module/qa/bug/sink/sink.py#L12-L63)), the adapter sink with its retries (lines [`87-204`](../../../src/hscaffold/module/qa/bug/sink/tool/tool.py#L87-L204)) and the file sink, which writes a Markdown file, a JSON copy and the attachments (lines [`84-113`](../../../src/hscaffold/module/qa/bug/sink/file/file.py#L84-L113)).
- [`src/hscaffold/module/qa/bug/ledger/ledger.py`](../../../src/hscaffold/module/qa/bug/ledger/ledger.py): one JSON file per fingerprint, with sorted keys so that the same report gives the same bytes (lines [`86-98`](../../../src/hscaffold/module/qa/bug/ledger/ledger.py#L86-L98)), left untouched when unchanged (lines [`134-161`](../../../src/hscaffold/module/qa/bug/ledger/ledger.py#L134-L161)).
- [`src/hscaffold/module/qa/bug/redaction/redaction.py`](../../../src/hscaffold/module/qa/bug/redaction/redaction.py): the secret patterns, those of the bug report model plus a password pattern (line [`28`](../../../src/hscaffold/module/qa/bug/redaction/redaction.py#L28)).
- [`src/hscaffold/module/qa/bug/fingerprint/fingerprint.py`](../../../src/hscaffold/module/qa/bug/fingerprint/fingerprint.py): the fingerprint, SHA-256 of the normalised kind, reference, persona, surface and symptom (lines [`56-118`](../../../src/hscaffold/module/qa/bug/fingerprint/fingerprint.py#L56-L118)). Nothing in the source tree calls it yet.
- [`src/hscaffold/module/qa/bug/body/body.py`](../../../src/hscaffold/module/qa/bug/body/body.py): the title, body and labels of an item (lines [`42-103`](../../../src/hscaffold/module/qa/bug/body/body.py#L42-L103)).
- [`src/hscaffold/module/qa/bug/exception/bug_errors.py`](../../../src/hscaffold/module/qa/bug/exception/bug_errors.py) and [`src/hscaffold/module/qa/report/exception/report_errors.py`](../../../src/hscaffold/module/qa/report/exception/report_errors.py): the refusals of the filing and of the report.
- [`src/hscaffold/module/qa/report/run/run.py`](../../../src/hscaffold/module/qa/report/run/run.py) and [`src/hscaffold/module/qa/report/run/factory/factory.py`](../../../src/hscaffold/module/qa/report/run/factory/factory.py): the asynchronous run and its factory.
- [`src/hscaffold/module/qa/report/text/text.py`](../../../src/hscaffold/module/qa/report/text/text.py): the plain form of the screen (the filing lines are at [`179-203`](../../../src/hscaffold/module/qa/report/text/text.py#L179-L203)), and [`src/hscaffold/module/qa/report/file/file.py`](../../../src/hscaffold/module/qa/report/file/file.py), which writes it.
- [`src/hscaffold/model/module/qa/bug/filing/entry/entry.py`](../../../src/hscaffold/model/module/qa/bug/filing/entry/entry.py), [`src/hscaffold/model/module/qa/bug/filing/summary/summary.py`](../../../src/hscaffold/model/module/qa/bug/filing/summary/summary.py) and [`src/hscaffold/model/module/qa/bug/filing/enums.py`](../../../src/hscaffold/model/module/qa/bug/filing/enums.py): one finding's outcome, the summary of a filing (which checks the cap against its entries, lines [`243-263`](../../../src/hscaffold/model/module/qa/bug/filing/summary/summary.py#L243-L263)) and the two enums, with their refusals in [`src/hscaffold/model/module/qa/bug/filing/entry/exception/filing_entry_exceptions.py`](../../../src/hscaffold/model/module/qa/bug/filing/entry/exception/filing_entry_exceptions.py) and [`src/hscaffold/model/module/qa/bug/filing/summary/exception/filing_summary_exceptions.py`](../../../src/hscaffold/model/module/qa/bug/filing/summary/exception/filing_summary_exceptions.py).
- [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) and [`src/hscaffold/model/module/qa/README.md`](../../../src/hscaffold/model/module/qa/README.md): the filing and the report described, with what the code does not do in the tool.
- Package markers: the new `__init__.py` files of the folders above.
- Tests: the flow in [`tests/module/qa/bug/filing/test_route.py`](../../../tests/module/qa/bug/filing/test_route.py), [`tests/module/qa/bug/filing/test_repeat.py`](../../../tests/module/qa/bug/filing/test_repeat.py), [`tests/module/qa/bug/filing/test_cap.py`](../../../tests/module/qa/bug/filing/test_cap.py), [`tests/module/qa/bug/filing/test_secret.py`](../../../tests/module/qa/bug/filing/test_secret.py) and [`tests/module/qa/bug/filing/test_item.py`](../../../tests/module/qa/bug/filing/test_item.py); a stand-in tool in [`tests/module/qa/bug/stand_in_tool.py`](../../../tests/module/qa/bug/stand_in_tool.py); the sinks in [`tests/module/qa/bug/sink/tool/test_tool.py`](../../../tests/module/qa/bug/sink/tool/test_tool.py) and [`tests/module/qa/bug/sink/file/test_file.py`](../../../tests/module/qa/bug/sink/file/test_file.py); the run in [`tests/module/qa/report/run/run/test_run.py`](../../../tests/module/qa/report/run/run/test_run.py); the rest mirror their source folders.

## 🧪 How to test it

```bash
uv run pytest tests/module/qa/bug tests/module/qa/report tests/model/module/qa/bug -n 2
```

It runs the filing, the sinks, the report and the two new models against real folders and a stand-in adapter.

## 🧾 Evidence

- [All checks](tests-evidences/verdict.json): passed, on the ticket's changes merged onto the develop branch ([note](tests-evidences/onto-develop.txt)).
- [pytest](tests-evidences/pytest.txt): 32528 passed, 58 skipped, 1 warning.
- [Harness tests](tests-evidences/pytest-harness.txt): 3813 passed.
- [ruff check](tests-evidences/ruff-check.txt): passed.
- [ruff format](tests-evidences/ruff-format.txt): 66 files already formatted.
- [mypy](tests-evidences/mypy.txt): no issues found.
- [Ticket references](tests-evidences/ticket-refs.txt): passed.
- [Folder limits with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder over the limit.
- [Review findings of round 1](tests-evidences/review-findings.json): three blocking findings, confirmed fixed in the continued round.

## 🧐 Assumptions accepted

- The project-management interface has no reopen or add-occurrence operation. The filing records reopened and seen again in the ledger and the report only, and the README and the enum docstrings say so. Accepted: the fourth assumption of TICKET.md asks for exactly this record.
- Won't fix and duplicate are read from the ledger only, never from the tool. Accepted: this is the conservative reading, and it is written down in PROGRESS.md.
- Once one read fails every attempt, the tool is not asked again in the same run, and the run stops as resumable. Accepted: UC-F8-05 asks for a resumable stop that still writes the report and the ledger.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/qa/bug/filing/filing.py`](../../../src/hscaffold/module/qa/bug/filing/filing.py) [`tests/module/qa/bug/filing/test_route.py`](../../../tests/module/qa/bug/filing/test_route.py) | After the tool stops answering in `_triage`, a known item that the tool would report closed is shown as seen again, not reopened, because it is not read. Its ledger state is not changed, so the next run reads it again. This is acceptable as a degraded result. Say it in the Notes of `_triage`, or add a test that a reported entry keeps its state after the interruption. |
| [REVIEW.md](REVIEW.md) | It still holds the round-1 note: three blocking findings, and the out-of-scope failure classifier change listed under What changed. Replace it with the confirm-fixes note when the documents are written. |
