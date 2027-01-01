from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple, Type

import pytest
from pydantic import BaseModel, JsonValue

from hscaffold.core.terminal.log.mask import SecretMask
from hscaffold.model.module.board.view.screen.screen import BoardScreen
from hscaffold.model.module.board.view.ticket.ticket import BoardTicketLine
from hscaffold.model.module.board.watch.table.table import WatchTable
from hscaffold.model.module.lifecycle.doctor.diagnostic.diagnostic import Diagnostic
from hscaffold.model.module.mcp.answer.answer import McpAnswer
from hscaffold.model.module.mcp.progress.progress import TicketProgress
from hscaffold.module.mcp.answer.answer import McpAnswerBuilder
from hscaffold.module.mcp.catalog.catalog import McpCatalogSection
from hscaffold.module.mcp.dispatch.dispatch import McpDispatch
from hscaffold.module.mcp.tool.progress.progress import ProgressReportTool
from tests.contract.mcp.server.client import McpStdioClient


class TestUntrusted:
    MODELS: ClassVar[Dict[str, Type[BaseModel]]] = {
        "board-show": BoardScreen,
        "ticket-status": BoardTicketLine,
        "progress-report": TicketProgress,
        "doctor": Diagnostic,
        "pull-request-watch": WatchTable,
    }
    COMMENT_KEYS: ClassVar[Tuple[str, ...]] = ("body", "comment", "comments")

    def _result(self, answer: McpAnswer) -> Dict[str, JsonValue]:
        return {entry.key: entry.value for entry in answer.result}

    def _at(self, result: Dict[str, JsonValue], path: str) -> JsonValue:
        value: JsonValue = result
        for key in path.split("."):
            if isinstance(value, list):
                value = value[int(key)]
            else:
                assert isinstance(value, dict), f"Nothing holds {key!r} in {path!r}."
                value = value[key]
        return value

    def _keys(self, value: JsonValue) -> List[str]:
        if isinstance(value, dict):
            return [*value, *(key for item in value.values() for key in self._keys(item))]
        if isinstance(value, list):
            return [key for item in value for key in self._keys(item)]
        return []

    @pytest.mark.parametrize(
        ("tool", "arguments", "paths"),
        [
            (
                "board-show",
                {"phase": "P1"},
                {"phases.0.tickets.0.title": "title", "phases.0.tickets.0.assignee": "person"},
            ),
            ("ticket-status", {"ticket": "T1.01"}, {"title": "title", "assignee": "person"}),
            (
                "progress-report",
                {"ticket": "T1.01"},
                {"assumptions.0": "assumption", "events.0": "event", "follow-ups.0": "follow-up"},
            ),
        ],
    )
    def test_text_from_outside_is_marked_untrusted_and_null_in_the_result(
        self,
        client: McpStdioClient,
        outside_texts: Dict[str, str],
        tool: str,
        arguments: Dict[str, JsonValue],
        paths: Dict[str, str],
    ) -> None:
        (result,) = asyncio.run(client.converse([(tool, arguments)]))

        answer = McpAnswer.model_validate(result["structuredContent"])
        untrusted = {entry.path: entry.text for entry in answer.untrusted}
        for path, name in paths.items():
            assert untrusted[path] == outside_texts[name]
            assert self._at(self._result(answer), path) is None
        assert [text for text in outside_texts.values() if text in json.dumps(self._result(answer))] == []

    def test_every_answer_restores_to_its_output_model(
        self, client: McpStdioClient, tool_calls: List[Tuple[str, Dict[str, JsonValue]]]
    ) -> None:
        results = asyncio.run(client.converse(tool_calls))

        builder = McpAnswerBuilder()
        for (tool, _), result in zip(tool_calls, results, strict=True):
            answer = McpAnswer.model_validate(result["structuredContent"])
            assert isinstance(builder.restore(answer, self.MODELS[tool]), self.MODELS[tool])

    def test_no_answer_holds_a_token_or_the_body_of_a_comment(
        self, client: McpStdioClient, token: str, tool_calls: List[Tuple[str, Dict[str, JsonValue]]]
    ) -> None:
        results = asyncio.run(client.converse(tool_calls))

        assert [line for line in client.lines if token.encode("utf-8") in line] == []
        assert token.encode("utf-8") not in client.stderr
        keys = [key for result in results for key in self._keys(result)]
        assert [key for key in keys if key in self.COMMENT_KEYS] == []

    def test_a_registered_secret_in_a_text_of_the_project_is_masked(self, project: Path, token: str) -> None:
        progress = project / "docs" / "tickets" / "T1.01" / "PROGRESS.md"
        with progress.open("a", encoding="utf-8") as stream:
            stream.write(f"- Use the token {token} next time\n")
        mask = SecretMask()
        mask.register(token)
        dispatch = McpDispatch(McpCatalogSection().read(), [ProgressReportTool(project)], McpAnswerBuilder(mask=mask))

        answer = asyncio.run(dispatch.call("progress-report", {"ticket": "T1.01"}))

        dumped = answer.model_dump_json(by_alias=True)
        assert token not in dumped
        assert f"Use the token {SecretMask.MASK} next time" in dumped
