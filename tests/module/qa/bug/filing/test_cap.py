from __future__ import annotations

import asyncio
from typing import Callable, Dict, List

from pydantic import JsonValue

from hscaffold.model.module.qa.bug.enums import BugState
from hscaffold.model.module.qa.bug.filing.enums import FilingStatus
from hscaffold.model.module.qa.enums import Severity
from hscaffold.module.qa.bug.filing.filing import BugFiling
from hscaffold.module.qa.bug.ledger.ledger import BugLedger
from hscaffold.module.qa.bug.sink.tool.tool import ToolBugSink
from tests.module.qa.bug.stand_in_tool import StandInTool


class TestCap:
    SEVERITIES = (Severity.S3, Severity.S1, Severity.S4, Severity.S2, Severity.S4)

    def _bugs(self, make_finding: Callable[..., Dict[str, JsonValue]]) -> List[Dict[str, JsonValue]]:
        return [
            make_finding(f"symptom {chr(97 + index)}", severity=severity)
            for index, severity in enumerate(self.SEVERITIES)
        ]

    def test_the_cap_of_new_items_is_fifty(self) -> None:
        assert BugFiling.NEW_ITEMS_MAX == 50

    def test_the_cap_files_the_most_severe_and_holds_the_rest(
        self, filing: Callable[..., BugFiling], make_finding: Callable[..., Dict[str, JsonValue]]
    ) -> None:
        tool = StandInTool()
        bugs = self._bugs(make_finding)
        summary = asyncio.run(filing(ToolBugSink(tool, delay_s=0.0), new_items_max=2).file(bugs))
        by_status = {status: {e.fingerprint for e in summary.entries if e.status == status} for status in FilingStatus}
        assert by_status[FilingStatus.FILED] == {str(bugs[1]["fingerprint"]), str(bugs[3]["fingerprint"])}
        assert len(by_status[FilingStatus.HELD]) == 3
        assert summary.cap == 2
        assert summary.cap_reached is True
        assert [item[3] for item in tool.filed] == [str(bugs[1]["fingerprint"]), str(bugs[3]["fingerprint"])]

    def test_a_held_bug_is_in_the_ledger_as_new_without_a_remote(
        self,
        filing: Callable[..., BugFiling],
        make_finding: Callable[..., Dict[str, JsonValue]],
        ledger: BugLedger,
    ) -> None:
        bugs = self._bugs(make_finding)
        asyncio.run(filing(ToolBugSink(StandInTool(), delay_s=0.0), new_items_max=2).file(bugs))
        for index in (0, 2, 4):
            report = ledger.read(str(bugs[index]["fingerprint"]))
            assert report is not None
            assert report.state == BugState.NEW
            assert report.remote is None

    def test_a_later_filing_files_the_held_bugs(
        self,
        filing: Callable[..., BugFiling],
        make_finding: Callable[..., Dict[str, JsonValue]],
        ledger: BugLedger,
    ) -> None:
        tool = StandInTool()
        bugs = self._bugs(make_finding)
        asyncio.run(filing(ToolBugSink(tool, delay_s=0.0), new_items_max=2).file(bugs))
        summary = asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file(bugs))
        assert summary.filed_count == 3
        assert summary.cap_reached is False
        assert len(tool.filed) == 5
        for bug in bugs:
            report = ledger.read(str(bug["fingerprint"]))
            assert report is not None
            assert report.state == BugState.REPORTED
            assert report.remote is not None

    def test_the_bugs_are_filed_from_the_most_severe_to_the_least(
        self, filing: Callable[..., BugFiling], make_finding: Callable[..., Dict[str, JsonValue]]
    ) -> None:
        tool = StandInTool()
        bugs = self._bugs(make_finding)
        asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file(bugs))
        order = [str(bugs[index]["fingerprint"]) for index in (1, 3, 0)]
        assert [item[3] for item in tool.filed][:3] == order
