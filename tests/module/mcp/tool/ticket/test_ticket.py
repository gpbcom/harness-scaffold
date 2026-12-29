from __future__ import annotations

# Standard library imports
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.board.view.ticket.ticket import BoardTicketLine
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.mcp.argument.argument import McpToolArguments
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation
from hscaffold.module.mcp.exception import SEMcpBoardUnreadable, SEMcpTicketUnknown, SEMcpToolArgumentMissing
from hscaffold.module.mcp.tool.ticket.ticket import TicketStatusTool
from tests.module.board.board.sample_roadmap import SampleRoadmap


class TestTicketStatusTool:
    def test_it_is_the_ticket_status_operation_and_answers_a_ticket_line(self) -> None:
        assert TicketStatusTool.OPERATION is McpOperation.TICKET_STATUS
        assert TicketStatusTool.OUTPUT_MODEL is BoardTicketLine

    def test_the_answer_is_the_line_of_the_ticket(
        self, roots: ScopeRoots, run_read_only: Callable, capsys: pytest.CaptureFixture[str]
    ) -> None:
        line = run_read_only(TicketStatusTool(roots.project).answer(McpToolArguments(ticket="T1.04")))

        assert line.roadmap_id == "T1.04"
        assert "Checks" in line.title
        assert line.assignee == "ada"
        assert capsys.readouterr().out == ""

    def test_a_missing_ticket_argument_is_refused(self, roots: ScopeRoots, run_read_only: Callable) -> None:
        with pytest.raises(SEMcpToolArgumentMissing):
            run_read_only(TicketStatusTool(roots.project).answer(McpToolArguments()))

    def test_a_ticket_no_line_holds_is_unknown(self, roots: ScopeRoots, run_read_only: Callable) -> None:
        with pytest.raises(SEMcpTicketUnknown):
            run_read_only(TicketStatusTool(roots.project).answer(McpToolArguments(ticket="T9.99")))

    def test_a_malformed_roadmap_is_an_unreadable_board(self, roots: ScopeRoots, run_read_only: Callable) -> None:
        SampleRoadmap().write(roots.project, unknown_prerequisite=True)

        with pytest.raises(SEMcpBoardUnreadable):
            run_read_only(TicketStatusTool(roots.project).answer(McpToolArguments(ticket="T1.04")))
