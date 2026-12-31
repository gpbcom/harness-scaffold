from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.bug.enums import BugState
from hscaffold.model.module.qa.bug.filing.enums import FilingStatus, SinkKind
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.verdict.verdict import RunVerdict
from hscaffold.module.qa.bug.exception import SEBugSinkRefused, SEBugToolUnauthorized
from hscaffold.module.qa.bug.filing.filing import BugFiling
from hscaffold.module.qa.bug.ledger.ledger import BugLedger
from hscaffold.module.qa.bug.sink.file.file import FileBugSink
from hscaffold.module.qa.bug.sink.sink import BugSink
from hscaffold.module.qa.bug.sink.tool.tool import ToolBugSink
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.report.run.run import QaReportRun
from hscaffold.module.qa.verdict.store.store import VerdictStore
from tests.module.qa.bug.stand_in_tool import StandInTool


class TestRoute:
    def _findings(self, make_finding: Callable[..., Dict[str, JsonValue]]) -> List[Dict[str, JsonValue]]:
        return [make_finding("closed order accepts a line"), make_finding("closed order loses a line")]

    def test_the_file_sink_is_named_in_the_summary(
        self, filing: Callable[..., BugFiling], make_finding: Callable[..., Dict[str, JsonValue]], tmp_path: Path
    ) -> None:
        summary = asyncio.run(filing(FileBugSink(tmp_path / "sink")).file(self._findings(make_finding)))
        assert summary.sink == SinkKind.FILE
        assert summary.tool == "file sink"

    def test_the_tool_sink_is_named_in_the_summary(
        self, filing: Callable[..., BugFiling], make_finding: Callable[..., Dict[str, JsonValue]]
    ) -> None:
        sink = ToolBugSink(StandInTool(), delay_s=0.0)
        summary = asyncio.run(filing(sink).file(self._findings(make_finding)))
        assert summary.sink == SinkKind.TOOL
        assert summary.tool == sink.describe()

    def test_a_sink_of_another_kind_is_refused_before_anything_happens(
        self,
        filing: Callable[..., BugFiling],
        make_finding: Callable[..., Dict[str, JsonValue]],
        foreign_sink: BugSink,
        foreign_calls: List[str],
        ledger_folder: Path,
    ) -> None:
        with pytest.raises(SEBugSinkRefused):
            asyncio.run(filing(foreign_sink).file(self._findings(make_finding)))
        assert foreign_calls == []
        assert not ledger_folder.exists() or not list(ledger_folder.rglob("*.json"))

    def test_an_unauthorized_tool_files_nothing_and_writes_no_ledger(
        self,
        filing: Callable[..., BugFiling],
        make_finding: Callable[..., Dict[str, JsonValue]],
        ledger_folder: Path,
    ) -> None:
        tool = StandInTool(unauthorized=True)
        with pytest.raises(SEBugToolUnauthorized):
            asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file(self._findings(make_finding)))
        assert tool.filed == []
        assert not ledger_folder.exists() or not list(ledger_folder.rglob("*.json"))

    def test_an_unreachable_tool_interrupts_the_filing_without_raising(
        self,
        filing: Callable[..., BugFiling],
        make_finding: Callable[..., Dict[str, JsonValue]],
        ledger: BugLedger,
    ) -> None:
        tool = StandInTool(unreachable=ToolBugSink.RETRIES + 1)
        findings = self._findings(make_finding)
        summary = asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file(findings))
        assert summary.interrupted is True
        assert {entry.status for entry in summary.entries} == {FilingStatus.UNFILED}
        assert len(tool.filed) == ToolBugSink.RETRIES
        assert tool.issues == {}
        for finding in findings:
            report = ledger.read(str(finding["fingerprint"]))
            assert report is not None
            assert report.state == BugState.NEW
            assert report.remote is None

    def test_a_tool_that_cannot_read_a_known_item_interrupts_the_filing_and_files_nothing(
        self,
        filing: Callable[..., BugFiling],
        make_finding: Callable[..., Dict[str, JsonValue]],
        seed: Callable[..., BugReport],
        ledger: BugLedger,
    ) -> None:
        known = self._findings(make_finding)
        for number, finding in enumerate(known, start=1):
            seed(finding, BugState.REPORTED, f"PROJ-{number}")
        fresh = make_finding("closed order duplicates a line")
        tool = StandInTool(read_unreachable=ToolBugSink.RETRIES)

        summary = asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file([*known, fresh]))

        assert summary.interrupted is True
        assert tool.reads == ["PROJ-1"] * ToolBugSink.RETRIES
        assert tool.filed == []
        statuses = {entry.fingerprint: entry.status for entry in summary.entries}
        assert [statuses[str(finding["fingerprint"])] for finding in known] == [FilingStatus.SEEN_AGAIN] * 2
        assert statuses[str(fresh["fingerprint"])] == FilingStatus.UNFILED
        stored = ledger.read(str(fresh["fingerprint"]))
        assert stored is not None
        assert stored.state == BugState.NEW

    def test_the_report_is_still_written_when_a_known_item_cannot_be_read(
        self,
        make_finding: Callable[..., Dict[str, JsonValue]],
        seed: Callable[..., BugReport],
        run_folder: Path,
        ledger_folder: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setattr(ToolBugSink, "DELAY_S", 0.0)
        VerdictStore().write(run_folder, RunVerdict.model_validate(FleetContract(ContractName.VERDICT).example()))
        finding = make_finding("closed order accepts a line")
        seed(finding, BugState.REPORTED, "PROJ-1")
        tool = StandInTool(read_unreachable=ToolBugSink.RETRIES)
        run = QaReportRun(run_folder, ledger_folder, [finding], adapter=tool)

        asyncio.run(run.execute())

        assert run.summary is not None
        assert run.summary.interrupted is True
        assert (run_folder / "REPORT.md").read_text(encoding="utf-8") == run.text + "\n"

    def test_a_degraded_tool_leaves_the_items_unfiled(
        self, filing: Callable[..., BugFiling], make_finding: Callable[..., Dict[str, JsonValue]]
    ) -> None:
        summary = asyncio.run(
            filing(ToolBugSink(StandInTool(degraded=True), delay_s=0.0)).file(self._findings(make_finding))
        )
        assert {entry.status for entry in summary.entries} == {FilingStatus.UNFILED}
        assert summary.filed_count == 0

    def test_a_dry_run_writes_no_ledger_file(
        self,
        filing: Callable[..., BugFiling],
        make_finding: Callable[..., Dict[str, JsonValue]],
        ledger_folder: Path,
    ) -> None:
        summary = asyncio.run(
            filing(ToolBugSink(StandInTool(), delay_s=0.0), dry_run=True).file(self._findings(make_finding))
        )
        assert summary.dry_run is True
        assert not ledger_folder.exists() or not list(ledger_folder.rglob("*.json"))
