from __future__ import annotations

import asyncio
from typing import Callable, Dict

import pytest
from pydantic import JsonValue

from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.bug.enums import BugState
from hscaffold.model.module.qa.bug.filing.enums import FilingStatus
from hscaffold.model.module.qa.enums import FindingKind
from hscaffold.module.qa.bug.filing.filing import BugFiling
from hscaffold.module.qa.bug.ledger.ledger import BugLedger
from hscaffold.module.qa.bug.sink.tool.tool import ToolBugSink
from tests.module.qa.bug.stand_in_tool import StandInTool


class TestRepeat:
    def test_the_same_findings_filed_twice_give_one_item_per_fingerprint(
        self, filing: Callable[..., BugFiling], make_finding: Callable[..., Dict[str, JsonValue]]
    ) -> None:
        tool = StandInTool()
        findings = [make_finding("closed order accepts a line"), make_finding("closed order loses a line")]
        first = asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file(findings))
        second = asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file(findings))
        assert sorted(item[3] for item in tool.filed) == sorted(str(item["fingerprint"]) for item in findings)
        assert [entry.fingerprint for entry in first.entries] == [entry.fingerprint for entry in second.entries]

    def test_the_second_filing_only_sees_the_items_again(
        self, filing: Callable[..., BugFiling], make_finding: Callable[..., Dict[str, JsonValue]]
    ) -> None:
        tool = StandInTool()
        findings = [make_finding("closed order accepts a line"), make_finding("closed order loses a line")]
        first = asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file(findings))
        second = asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file(findings))
        assert first.filed_count == 2
        assert second.filed_count == 0
        assert {entry.status for entry in second.entries} == {FilingStatus.SEEN_AGAIN}

    def test_a_second_run_merges_its_occurrence_into_the_ledger(
        self,
        filing: Callable[..., BugFiling],
        make_finding: Callable[..., Dict[str, JsonValue]],
        ledger: BugLedger,
    ) -> None:
        tool = StandInTool()
        first = make_finding("closed order accepts a line", run="run-1")
        second = make_finding("closed order accepts a line", run="run-2")
        asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file([first]))
        asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file([second]))
        report = ledger.read(str(first["fingerprint"]))
        assert report is not None
        assert [occurrence.run for occurrence in report.occurrences] == ["run-1", "run-2"]
        assert len(tool.filed) == 1

    def test_the_same_run_twice_adds_no_duplicate_occurrence(
        self,
        filing: Callable[..., BugFiling],
        make_finding: Callable[..., Dict[str, JsonValue]],
        ledger: BugLedger,
    ) -> None:
        tool = StandInTool()
        finding = make_finding("closed order accepts a line", run="run-1")
        asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file([finding]))
        asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file([finding]))
        report = ledger.read(str(finding["fingerprint"]))
        assert report is not None
        assert [occurrence.run for occurrence in report.occurrences] == ["run-1"]

    @pytest.mark.parametrize(
        ("state", "status"),
        [(BugState.WONT_FIX, FilingStatus.WONT_FIX), (BugState.DUPLICATE, FilingStatus.DUPLICATE)],
    )
    def test_a_report_the_team_declined_is_never_reopened(
        self,
        filing: Callable[..., BugFiling],
        make_finding: Callable[..., Dict[str, JsonValue]],
        seed: Callable[..., BugReport],
        ledger: BugLedger,
        state: BugState,
        status: FilingStatus,
    ) -> None:
        tool = StandInTool()
        finding = make_finding("closed order accepts a line", run="run-1")
        seed(finding, state, remote="PROJ-9")
        summary = asyncio.run(
            filing(ToolBugSink(tool, delay_s=0.0)).file([make_finding("closed order accepts a line", run="run-2")])
        )
        report = ledger.read(str(finding["fingerprint"]))
        assert tool.filed == []
        assert [entry.status for entry in summary.entries] == [status]
        assert report is not None
        assert report.state == state
        assert [occurrence.run for occurrence in report.occurrences] == ["run-1", "run-2"]

    def test_a_remote_the_tool_reports_closed_is_reopened(
        self,
        filing: Callable[..., BugFiling],
        make_finding: Callable[..., Dict[str, JsonValue]],
        ledger: BugLedger,
    ) -> None:
        tool = StandInTool(closed=["PROJ-1"])
        finding = make_finding("closed order accepts a line")
        asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file([finding]))
        summary = asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file([finding]))
        report = ledger.read(str(finding["fingerprint"]))
        assert [entry.status for entry in summary.entries] == [FilingStatus.REOPENED]
        assert report is not None
        assert report.state == BugState.REOPENED
        assert len(tool.filed) == 1

    def test_a_ledger_report_the_team_closed_is_reopened(
        self,
        filing: Callable[..., BugFiling],
        make_finding: Callable[..., Dict[str, JsonValue]],
        seed: Callable[..., BugReport],
        ledger: BugLedger,
    ) -> None:
        tool = StandInTool()
        finding = make_finding("closed order accepts a line", kind=FindingKind.BUG)
        seed(finding, BugState.CLOSED, remote="PROJ-9")
        summary = asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file([finding]))
        report = ledger.read(str(finding["fingerprint"]))
        assert [entry.status for entry in summary.entries] == [FilingStatus.REOPENED]
        assert report is not None
        assert report.state == BugState.REOPENED
        assert tool.filed == []
