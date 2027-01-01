from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.mcp.answer.answer import McpAnswer
from hscaffold.model.module.mcp.catalog.catalog import McpCatalog
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation
from hscaffold.module.mcp.dispatch.dispatch import McpDispatch
from hscaffold.module.mcp.exception import (
    SEMcpCatalogMismatch,
    SEMcpToolArgumentMissing,
    SEMcpToolArgumentsInvalid,
    SEMcpToolUnknown,
)
from hscaffold.module.mcp.tool.progress.progress import ProgressReportTool
from hscaffold.module.mcp.tool.tool import McpTool
from tests.module.mcp.dispatch.stand_in_tool import StandInTool

SCHEMA: Dict[str, JsonValue] = {"type": "object", "properties": {"ticket": {"type": "string"}}}


def an_entry(name: str, operation: McpOperation, output_model: str = "TicketProgress") -> Dict[str, JsonValue]:
    return {
        "name": name,
        "description": f"Reads {name}.",
        "operation": operation.value,
        "input-schema": SCHEMA,
        "output-model": output_model,
        "untrusted": ["events.*", "follow-ups.*"],
    }


def a_catalog(*entries: Dict[str, JsonValue]) -> McpCatalog:
    return McpCatalog.model_validate({"tools": list(entries)})


PROGRESS = an_entry("progress-report", McpOperation.PROGRESS_REPORT)


class TestMcpDispatch:
    def test_each_entry_is_described_in_catalogue_order_with_the_schema_of_an_answer(self) -> None:
        catalog = a_catalog(an_entry("ticket-status", McpOperation.TICKET_STATUS), PROGRESS)
        tools: List[McpTool] = [StandInTool(), StandInTool.of(McpOperation.TICKET_STATUS)]

        descriptions = McpDispatch(catalog, tools).describe()

        assert [description.name for description in descriptions] == ["ticket-status", "progress-report"]
        first = descriptions[0]
        assert first.description == "Reads ticket-status."
        assert first.input_schema.model_dump(by_alias=True) == SCHEMA
        assert first.output_model == "TicketProgress"
        assert first.output_schema.model_dump(by_alias=True) == McpAnswer.model_json_schema(by_alias=True)

    @pytest.mark.parametrize(
        "entry",
        [
            an_entry("doctor", McpOperation.DOCTOR),
            an_entry("progress-report", McpOperation.PROGRESS_REPORT, "Diagnostic"),
        ],
        ids=["an-operation-with-no-tool", "another-output-model"],
    )
    def test_an_entry_that_matches_no_tool_is_refused_when_listed_and_when_called(
        self, entry: Dict[str, JsonValue]
    ) -> None:
        dispatch = McpDispatch(a_catalog(entry), [StandInTool()])

        with pytest.raises(SEMcpCatalogMismatch):
            dispatch.describe()
        with pytest.raises(SEMcpCatalogMismatch):
            asyncio.run(dispatch.call(str(entry["name"]), {}))

    def test_a_name_no_entry_holds_is_unknown(self) -> None:
        tool = StandInTool()

        with pytest.raises(SEMcpToolUnknown):
            asyncio.run(McpDispatch(a_catalog(PROGRESS), [tool]).call("ticket-approve", {}))

        assert tool.received == []

    @pytest.mark.parametrize(
        "arguments",
        [{"ticket": "../etc"}, {"phase": "first"}, {"scope": "everywhere"}, {"path": "/etc/passwd"}],
    )
    def test_bad_arguments_are_refused_before_the_tool_runs(self, arguments: Dict[str, JsonValue]) -> None:
        tool = StandInTool()

        with pytest.raises(SEMcpToolArgumentsInvalid):
            asyncio.run(McpDispatch(a_catalog(PROGRESS), [tool]).call("progress-report", arguments))

        assert tool.received == []

    def test_a_missing_ticket_is_refused(self, tmp_path: Path) -> None:
        dispatch = McpDispatch(a_catalog(PROGRESS), [ProgressReportTool(tmp_path)])

        with pytest.raises(SEMcpToolArgumentMissing):
            asyncio.run(dispatch.call("progress-report", {}))

    def test_a_good_call_marks_the_texts_of_the_entry_as_untrusted(self) -> None:
        tool = StandInTool()

        answer = asyncio.run(McpDispatch(a_catalog(PROGRESS), [tool]).call("progress-report", {"ticket": "T1.02"}))

        assert [arguments.ticket for arguments in tool.received] == ["T1.02"]
        assert answer.tool == "progress-report"
        assert [text.path for text in answer.untrusted] == ["events.0", "events.1", "follow-ups.0"]
        assert answer.untrusted[0].text == "Wave 1 started."
        result = {entry.key: entry.value for entry in answer.result}
        assert result["ticket"] == "T1.02"
        assert result["events"] == [None, None]
        assert result["follow-ups"] == [None]
