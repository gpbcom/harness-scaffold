from __future__ import annotations

import pytest

from hscaffold.model.extension.adapter.pm.enums import FiledIssueKind
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.bug.filing.enums import SinkKind
from hscaffold.model.module.qa.enums import ContractName, FindingKind
from hscaffold.module.qa.bug.exception import SEBugSinkRefused, SEBugToolUnauthorized, SEBugToolUnreachable
from hscaffold.module.qa.bug.sink.tool.tool import ToolBugSink
from hscaffold.module.qa.contract.contract import FleetContract
from tests.module.qa.bug.stand_in_tool import StandInTool


class TestToolBugSink:
    def _report(self) -> BugReport:
        return BugReport.model_validate(FleetContract(ContractName.BUG_REPORT).example())

    def test_it_is_the_tool_sink_named_after_the_adapter(self) -> None:
        sink = ToolBugSink(StandInTool(), delay_s=0.0)
        assert sink.KIND is SinkKind.TOOL
        assert sink.describe() == "Stand-in tool"

    def test_a_report_is_filed_once_with_its_fields(self) -> None:
        tool = StandInTool()
        report = self._report()
        reference = ToolBugSink(tool, delay_s=0.0).file(report, "A title", "The body", ["bug", "qa"], {})
        assert reference == "PROJ-1"
        assert tool.filed == [("A title", "The body", ["bug", "qa"], report.fingerprint, FiledIssueKind.BUG)]

    def test_the_same_fingerprint_twice_gives_one_issue(self) -> None:
        tool = StandInTool()
        sink = ToolBugSink(tool, delay_s=0.0)
        first = sink.file(self._report(), "A title", "The body", [], {})
        second = sink.file(self._report(), "A title", "The body", [], {})
        assert first == second
        assert len(tool.issues) == 1

    @pytest.mark.parametrize(
        ("kind", "expected"),
        [
            (FindingKind.BUG, FiledIssueKind.BUG),
            (FindingKind.USABILITY_ISSUE, FiledIssueKind.USABILITY),
            (FindingKind.AMBIGUITY, FiledIssueKind.AMBIGUITY),
        ],
    )
    def test_each_kind_of_finding_maps_to_its_kind_of_issue(self, kind: FindingKind, expected: FiledIssueKind) -> None:
        tool = StandInTool()
        report = self._report().model_copy(update={"kind": kind})
        ToolBugSink(tool, delay_s=0.0).file(report, "A title", "The body", [], {})
        assert tool.filed[0][4] is expected

    def test_a_degradation_gives_no_reference(self) -> None:
        tool = StandInTool(degraded=True)
        assert ToolBugSink(tool, delay_s=0.0).file(self._report(), "A title", "The body", [], {}) is None

    def test_two_unreachable_calls_are_retried_and_the_item_is_filed(self) -> None:
        tool = StandInTool(unreachable=2)
        reference = ToolBugSink(tool, delay_s=0.0).file(self._report(), "A title", "The body", [], {})
        assert reference == "PROJ-1"
        assert len(tool.filed) == 3

    def test_more_unreachable_calls_than_the_retries_are_refused(self) -> None:
        tool = StandInTool(unreachable=ToolBugSink.RETRIES + 1)
        with pytest.raises(SEBugToolUnreachable):
            ToolBugSink(tool, delay_s=0.0).file(self._report(), "A title", "The body", [], {})
        assert len(tool.filed) == ToolBugSink.RETRIES

    def test_an_unauthorized_check_names_the_adapter_and_the_credentials_command(self) -> None:
        with pytest.raises(SEBugToolUnauthorized) as error:
            ToolBugSink(StandInTool(unauthorized=True), delay_s=0.0).check()
        assert "stand-in" in str(error.value)
        assert "hscaffold credentials set" in str(error.value)

    def test_an_authorized_check_passes(self) -> None:
        tool = StandInTool()
        ToolBugSink(tool, delay_s=0.0).check()
        assert tool.filed == []

    def test_a_test_defect_is_refused_and_calls_nothing(self) -> None:
        tool = StandInTool()
        report = self._report().model_copy(update={"kind": FindingKind.TEST_DEFECT})
        with pytest.raises(SEBugSinkRefused):
            ToolBugSink(tool, delay_s=0.0).file(report, "A title", "The body", [], {})
        assert tool.filed == []

    def test_closed_reads_the_item_from_the_tool(self) -> None:
        sink = ToolBugSink(StandInTool(closed=["PROJ-2"]), delay_s=0.0)
        assert sink.closed("PROJ-2") is True
        assert sink.closed("PROJ-1") is False

    def test_two_rate_limited_reads_are_retried_and_the_item_is_read(self) -> None:
        tool = StandInTool(closed=["PROJ-2"], read_unreachable=2)
        assert ToolBugSink(tool, delay_s=0.0).closed("PROJ-2") is True
        assert len(tool.reads) == 3

    def test_a_read_that_fails_every_attempt_is_refused(self) -> None:
        tool = StandInTool(read_unreachable=ToolBugSink.RETRIES)
        with pytest.raises(SEBugToolUnreachable):
            ToolBugSink(tool, delay_s=0.0).closed("PROJ-1")
        assert len(tool.reads) == ToolBugSink.RETRIES

    def test_attachments_are_never_sent(self) -> None:
        tool = StandInTool()
        ToolBugSink(tool, delay_s=0.0).file(self._report(), "A title", "The body", [], {"shot.txt": "secret"})
        assert "secret" not in repr(tool.filed)
