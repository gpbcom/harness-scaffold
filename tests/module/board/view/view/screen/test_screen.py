from __future__ import annotations

# Standard library imports
import asyncio
from functools import partial
from pathlib import Path
from typing import Callable, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.view.enums import BoardDataSource
from hscaffold.model.module.board.view.screen.screen import BoardScreen
from hscaffold.module.board.view.view import BoardView
from tests.module.board.view.view.helpers import BoardViewProject
from tests.module.board.view.view.stand_in_host import PullRequestHost
from tests.module.board.view.view.stand_in_tool import ListingTool


class TestScreen:
    @pytest.fixture
    def make_project(self, tmp_path: Path) -> Callable[..., BoardViewProject]:
        return partial(BoardViewProject, tmp_path)

    @pytest.fixture
    def tool(self) -> ListingTool:
        return ListingTool()

    @pytest.fixture
    def host(self, tmp_path: Path) -> PullRequestHost:
        return PullRequestHost(tmp_path / "project")

    def _read(
        self, project: BoardViewProject, view: BoardView, sync: bool = False, phase: Optional[str] = None
    ) -> Tuple[ExitCode, Optional[BoardScreen]]:
        read = asyncio.run(view.screen(sync=sync, phase=phase))
        assert project.porcelain() == ""
        return read

    def test_the_board_is_read_with_its_phases_and_nothing_is_printed(
        self, make_project: Callable[..., BoardViewProject]
    ) -> None:
        project = make_project()

        code, shown = self._read(project, BoardView(project.root, console=project.console))

        assert code is ExitCode.SUCCESS
        assert isinstance(shown, BoardScreen)
        assert shown.project == "demo"
        assert shown.tool is None
        assert shown.source is BoardDataSource.FILES
        assert shown.data_age_s is None
        assert shown.tool_unread is False
        assert [block.roadmap_id for block in shown.phases] == ["P1", "P2"]
        assert project.output() == ""

    def test_only_the_phase_asked_for_is_read(self, make_project: Callable[..., BoardViewProject]) -> None:
        project = make_project()

        code, shown = self._read(project, BoardView(project.root, console=project.console), phase="P2")

        assert code is ExitCode.SUCCESS
        assert isinstance(shown, BoardScreen)
        assert [block.roadmap_id for block in shown.phases] == ["P2"]
        assert project.output() == ""

    def test_the_pull_request_of_a_ticket_is_read_from_the_host(
        self, make_project: Callable[..., BoardViewProject], host: PullRequestHost
    ) -> None:
        project = make_project(host="github")
        project.git("branch", "feature/T1.04")
        host.add_pull_request("feature/T1.04", 7)

        code, shown = self._read(project, BoardView(project.root, console=project.console, host=host))

        assert code is ExitCode.SUCCESS
        assert isinstance(shown, BoardScreen)
        assert "find_pull_request" in host.calls
        assert project.output() == ""

    def test_a_roadmap_with_no_phase_page_gives_a_screen_with_no_phase(
        self, make_project: Callable[..., BoardViewProject]
    ) -> None:
        project = make_project(phases=False)

        code, shown = self._read(project, BoardView(project.root, console=project.console))

        assert code is ExitCode.SUCCESS
        assert shown == BoardScreen(project="demo", tool=None)
        assert project.output() == ""

    def test_a_malformed_roadmap_prints_the_error_and_gives_no_screen(
        self, make_project: Callable[..., BoardViewProject]
    ) -> None:
        project = make_project(malformed=True)

        code, shown = self._read(project, BoardView(project.root, console=project.console))

        assert code is ExitCode.FAILURE
        assert shown is None
        assert BoardView.ERROR_LINE in project.output()
        assert "T9.99" in project.output()

    def test_an_unknown_phase_prints_the_refusal_and_gives_no_screen(
        self, make_project: Callable[..., BoardViewProject]
    ) -> None:
        project = make_project()

        code, shown = self._read(project, BoardView(project.root, console=project.console), phase="P9")

        assert code is ExitCode.USAGE
        assert shown is None
        assert BoardView.PHASE_LINE.format(phase="P9") in project.output()
        assert project.counts() == {}

    def test_with_a_tool_the_cache_is_the_source_and_has_an_age(
        self, make_project: Callable[..., BoardViewProject], tool: ListingTool
    ) -> None:
        project = make_project(tool="github-projects")
        project.cache({"T1.04": TicketState.RUNNING}, age_s=3600)

        code, shown = self._read(project, BoardView(project.root, console=project.console, adapter=tool))

        assert code is ExitCode.SUCCESS
        assert isinstance(shown, BoardScreen)
        assert shown.tool == "github-projects"
        assert shown.source is BoardDataSource.CACHE
        assert shown.data_age_s is not None
        assert shown.data_age_s >= 3600
        assert shown.tool_unread is False
        assert "list_items" not in tool.calls
        assert project.output() == ""

    def test_sync_with_a_reachable_tool_gives_a_live_screen_and_prints_the_sync_line(
        self, make_project: Callable[..., BoardViewProject], tool: ListingTool
    ) -> None:
        project = make_project(tool="github-projects")
        project.cache({"T1.04": TicketState.PLANNED})
        tool.add_card("T1.04", TicketState.RUNNING)

        code, shown = self._read(project, BoardView(project.root, console=project.console, adapter=tool), sync=True)

        assert code is ExitCode.SUCCESS
        assert isinstance(shown, BoardScreen)
        assert shown.source is BoardDataSource.LIVE
        assert shown.data_age_s is None
        assert shown.tool_unread is False
        assert tool.calls.count("list_items") == 1
        assert BoardView.SYNC_LINE.format(tool="github-projects") in project.output()
        assert project.counts() == {}
