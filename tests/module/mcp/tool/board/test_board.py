from __future__ import annotations

# Standard library imports
import io
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.board.view.enums import BoardDataSource
from hscaffold.model.module.board.view.screen.screen import BoardScreen
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.mcp.argument.argument import McpToolArguments
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation
from hscaffold.module.board.view.view import BoardView
from hscaffold.module.mcp.exception import SEMcpBoardUnreadable
from hscaffold.module.mcp.tool.board.board import BoardShowTool
from tests.module.board.board.sample_roadmap import SampleRoadmap
from tests.module.board.view.view.stand_in_tool import ListingTool


class TestBoardShowTool:
    def test_it_is_the_board_show_operation_and_answers_a_board_screen(self) -> None:
        assert BoardShowTool.OPERATION is McpOperation.BOARD_SHOW
        assert BoardShowTool.OUTPUT_MODEL is BoardScreen

    def test_the_answer_is_the_screen_of_the_board_view(self, roots: ScopeRoots, run_read_only: Callable) -> None:
        screen = run_read_only(BoardShowTool(roots.project).answer(McpToolArguments()))

        assert screen.project == "demo"
        assert [phase.roadmap_id for phase in screen.phases] == ["P1", "P2"]
        assert [ticket.roadmap_id for ticket in screen.phases[1].tickets] == ["T2.01", "T2.02"]

    def test_the_phase_argument_keeps_only_that_phase(self, roots: ScopeRoots, run_read_only: Callable) -> None:
        screen = run_read_only(BoardShowTool(roots.project).answer(McpToolArguments(phase="P2")))

        assert [phase.roadmap_id for phase in screen.phases] == ["P2"]

    def test_an_unknown_phase_is_an_unreadable_board(self, roots: ScopeRoots, run_read_only: Callable) -> None:
        with pytest.raises(SEMcpBoardUnreadable):
            run_read_only(BoardShowTool(roots.project).answer(McpToolArguments(phase="P9")))

    def test_it_never_syncs_with_the_board_tool(self, roots: ScopeRoots, run_read_only: Callable) -> None:
        harness = roots.project / "harness.yaml"
        text = harness.read_text(encoding="utf-8")
        jira = "tool: jira\n  site: https://acme.atlassian.net\n  project: PRJ"
        harness.write_text(text.replace("tool: none", jira), encoding="utf-8")
        tool = ListingTool()
        console = TerminalConsole(ModeProbe(environment={}, stdout=io.StringIO(), plain=True))
        board = BoardView(roots.project, console=console, adapter=tool)

        screen = run_read_only(BoardShowTool(roots.project, board=board).answer(McpToolArguments()))

        assert tool.calls == []
        assert screen.source is not BoardDataSource.LIVE

    def test_a_malformed_roadmap_is_refused_and_said_on_stderr_only(
        self, roots: ScopeRoots, run_read_only: Callable, capsys: pytest.CaptureFixture[str]
    ) -> None:
        SampleRoadmap().write(roots.project, unknown_prerequisite=True)

        with pytest.raises(SEMcpBoardUnreadable):
            run_read_only(BoardShowTool(roots.project).answer(McpToolArguments()))

        captured = capsys.readouterr()
        assert captured.out == ""
        assert BoardView.ERROR_LINE in captured.err
