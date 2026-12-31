from __future__ import annotations

import ast
import asyncio
import inspect
from time import monotonic
from typing import List, Optional, Type

import pytest

from hscaffold.model.extension.adapter.pm.enums import FiledIssueKind
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolError,
    SEProjectToolRateLimitedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.bug.filing.enums import SinkKind
from hscaffold.model.module.qa.enums import ContractName, FindingKind
from hscaffold.module.qa.bug.exception import SEBugSinkRefused, SEBugToolUnauthorized, SEBugToolUnreachable
from hscaffold.module.qa.bug.sink.tool import tool as tool_module
from hscaffold.module.qa.bug.sink.tool.tool import ToolBugSink
from hscaffold.module.qa.contract.contract import FleetContract
from tests.module.qa.bug.stand_in_tool import StandInTool


class TestToolBugSink:
    def _report(self) -> BugReport:
        return BugReport.model_validate(FleetContract(ContractName.BUG_REPORT).example())

    def _file(self, sink: ToolBugSink, report: Optional[BugReport] = None) -> Optional[str]:
        return asyncio.run(sink.file(report if report else self._report(), "A title", "The body", [], {}))

    def _tree(self) -> List[ast.AST]:
        return list(ast.walk(ast.parse(inspect.getsource(tool_module))))

    def test_it_is_the_tool_sink_named_after_the_adapter(self) -> None:
        sink = ToolBugSink(StandInTool(), delay_s=0.0)
        assert sink.KIND is SinkKind.TOOL
        assert sink.describe() == "Stand-in tool"

    def test_it_makes_three_attempts_and_waits_two_seconds_by_default(self) -> None:
        assert ToolBugSink.RETRIES == 3
        assert ToolBugSink(StandInTool()).delay_s == ToolBugSink.DELAY_S == 2.0

    def test_a_report_is_filed_once_with_its_fields(self) -> None:
        tool = StandInTool()
        report = self._report()
        sink = ToolBugSink(tool, delay_s=0.0)
        reference = asyncio.run(sink.file(report, "A title", "The body", ["bug", "qa"], {}))
        assert reference == "PROJ-1"
        assert tool.filed == [("A title", "The body", ["bug", "qa"], report.fingerprint, FiledIssueKind.BUG)]

    def test_the_same_fingerprint_twice_gives_one_issue(self) -> None:
        tool = StandInTool()
        sink = ToolBugSink(tool, delay_s=0.0)
        assert self._file(sink) == self._file(sink)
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
        self._file(ToolBugSink(tool, delay_s=0.0), report)
        assert tool.filed[0][4] is expected

    def test_a_degradation_gives_no_reference(self) -> None:
        tool = StandInTool(degraded=True)
        assert self._file(ToolBugSink(tool, delay_s=0.0)) is None
        assert len(tool.filed) == 1

    @pytest.mark.parametrize("error_class", [SEProjectToolUnreachableError, SEProjectToolRateLimitedError])
    def test_a_filing_that_fails_every_attempt_is_called_three_times_and_refused(
        self, error_class: Type[SEProjectToolError]
    ) -> None:
        tool = StandInTool(unreachable=10, file_error=error_class)
        with pytest.raises(SEBugToolUnreachable) as error:
            self._file(ToolBugSink(tool, delay_s=0.0))
        assert len(tool.filed) == 3
        assert error.value.__cause__ is tool.raised[-1]
        assert isinstance(error.value.__cause__, error_class)

    @pytest.mark.parametrize("error_class", [SEProjectToolUnreachableError, SEProjectToolRateLimitedError])
    def test_a_filing_that_fails_twice_is_answered_on_the_third_call(
        self, error_class: Type[SEProjectToolError]
    ) -> None:
        tool = StandInTool(unreachable=2, file_error=error_class)
        assert self._file(ToolBugSink(tool, delay_s=0.0)) == "PROJ-1"
        assert len(tool.filed) == 3

    def test_the_waits_grow_by_the_delay_for_each_attempt(self) -> None:
        tool = StandInTool(unreachable=10)
        started = monotonic()
        with pytest.raises(SEBugToolUnreachable):
            self._file(ToolBugSink(tool, delay_s=0.05))
        assert monotonic() - started >= 0.15
        first, second, third = tool.moments
        assert second - first >= 0.049
        assert third - second >= 0.099

    def test_a_refused_credential_stops_a_filing_at_once(self) -> None:
        tool = StandInTool(unreachable=10, file_error=SEProjectToolUnauthorizedError)
        with pytest.raises(SEBugToolUnauthorized) as error:
            self._file(ToolBugSink(tool, delay_s=0.0))
        assert len(tool.filed) == 1
        assert error.value.__cause__ is tool.raised[0]

    def test_a_refused_credential_stops_a_read_at_once(self) -> None:
        tool = StandInTool(read_unreachable=10, read_error=SEProjectToolUnauthorizedError)
        with pytest.raises(SEBugToolUnauthorized):
            asyncio.run(ToolBugSink(tool, delay_s=0.0).closed("PROJ-1"))
        assert len(tool.reads) == 1

    def test_an_unauthorized_check_names_the_adapter_and_the_credentials_command(self) -> None:
        tool = StandInTool(unauthorized=True)
        with pytest.raises(SEBugToolUnauthorized) as error:
            asyncio.run(ToolBugSink(tool, delay_s=0.0).check())
        assert "stand-in" in str(error.value)
        assert "hscaffold credentials set" in str(error.value)
        assert tool.checks == 1

    @pytest.mark.parametrize("degraded", [False, True])
    def test_a_check_asks_once_and_accepts_a_degradation(self, degraded: bool) -> None:
        tool = StandInTool(check_degraded=degraded)
        asyncio.run(ToolBugSink(tool, delay_s=0.0).check())
        assert tool.checks == 1
        assert tool.filed == []

    def test_a_test_defect_is_refused_and_calls_nothing(self) -> None:
        tool = StandInTool()
        report = self._report().model_copy(update={"kind": FindingKind.TEST_DEFECT})
        with pytest.raises(SEBugSinkRefused):
            self._file(ToolBugSink(tool, delay_s=0.0), report)
        assert tool.filed == []

    def test_closed_reads_the_item_from_the_tool(self) -> None:
        sink = ToolBugSink(StandInTool(closed=["PROJ-2"]), delay_s=0.0)
        assert asyncio.run(sink.closed("PROJ-2")) is True
        assert asyncio.run(sink.closed("PROJ-1")) is False

    def test_a_read_that_degrades_is_taken_as_open(self) -> None:
        tool = StandInTool(closed=["PROJ-2"], read_degraded=True)
        assert asyncio.run(ToolBugSink(tool, delay_s=0.0).closed("PROJ-2")) is False
        assert len(tool.reads) == 1

    @pytest.mark.parametrize("error_class", [SEProjectToolUnreachableError, SEProjectToolRateLimitedError])
    def test_a_read_that_fails_twice_is_answered_on_the_third_call(self, error_class: Type[SEProjectToolError]) -> None:
        tool = StandInTool(closed=["PROJ-2"], read_unreachable=2, read_error=error_class)
        assert asyncio.run(ToolBugSink(tool, delay_s=0.0).closed("PROJ-2")) is True
        assert len(tool.reads) == 3

    @pytest.mark.parametrize("error_class", [SEProjectToolUnreachableError, SEProjectToolRateLimitedError])
    def test_a_read_that_fails_every_attempt_is_called_three_times_and_refused(
        self, error_class: Type[SEProjectToolError]
    ) -> None:
        tool = StandInTool(read_unreachable=10, read_error=error_class)
        with pytest.raises(SEBugToolUnreachable) as error:
            asyncio.run(ToolBugSink(tool, delay_s=0.0).closed("PROJ-1"))
        assert len(tool.reads) == 3
        assert error.value.__cause__ is tool.raised[-1]

    def test_attachments_are_never_sent(self) -> None:
        tool = StandInTool()
        sink = ToolBugSink(tool, delay_s=0.0)
        asyncio.run(sink.file(self._report(), "A title", "The body", [], {"shot.txt": "secret"}))
        assert "secret" not in repr(tool.filed)

    def test_it_imports_neither_time_nor_to_thread(self) -> None:
        nodes = self._tree()
        imported = [alias.name for node in nodes if isinstance(node, ast.Import) for alias in node.names]
        origins = [node.module for node in nodes if isinstance(node, ast.ImportFrom)]
        names = [alias.name for node in nodes if isinstance(node, ast.ImportFrom) for alias in node.names]
        assert "time" not in imported + origins
        assert "to_thread" not in names
        assert [node for node in nodes if isinstance(node, ast.Attribute) and node.attr == "to_thread"] == []

    def test_no_loop_surrounds_the_adapter_call(self) -> None:
        assert [node for node in self._tree() if isinstance(node, (ast.For, ast.AsyncFor, ast.While))] == []
