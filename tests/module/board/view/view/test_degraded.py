from __future__ import annotations

# Standard library imports
import inspect
from typing import Callable

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.module.board.view.view import BoardView
from tests.module.board.view.view.helpers import BoardViewProject
from tests.module.board.view.view.stand_in_host import PullRequestHost
from tests.module.board.view.view.stand_in_tool import ListingTool

EMPTY_LINE = "The roadmap has no phase page yet. Add one under the roadmap folder, then run hscaffold board create."
ERROR_LINE = "The board cannot be read: no cache, no tool and no roadmap."
TWO_DAYS_S = 172800


class TestDegraded:
    def test_an_unreachable_tool_shows_the_cache_with_its_age(
        self, make_project: Callable[..., BoardViewProject], tool: ListingTool
    ) -> None:
        project = make_project(tool="github-projects")
        path = project.cache({"T1.04": TicketState.RUNNING}, age_s=TWO_DAYS_S + 60)
        cached = path.read_bytes()
        tool.unreachable = True

        code = project.run(BoardView(project.root, console=project.console, adapter=tool).show(sync=True))

        assert code is ExitCode.SUCCESS
        assert "github-projects could not be read. Showing the cache, 2 days old." in project.output()
        assert "synced 2 days ago" in project.output()
        assert project.columns()["T1.04"] == "running"
        assert path.read_bytes() == cached

    def test_an_unreachable_tool_with_no_cache_shows_the_states_of_the_files(
        self, make_project: Callable[..., BoardViewProject], tool: ListingTool
    ) -> None:
        project = make_project(tool="github-projects")
        tool.unreachable = True

        code = project.run(BoardView(project.root, console=project.console, adapter=tool).show(sync=True))

        assert code is ExitCode.SUCCESS
        assert "github-projects could not be read. Showing the cache." in project.output()
        assert project.columns()["T1.04"] == "ready"

    def test_an_unreachable_git_host_leaves_the_pull_requests_unknown_and_names_the_adapter(
        self, make_project: Callable[..., BoardViewProject], host: PullRequestHost
    ) -> None:
        project = make_project(host="github")
        project.git("branch", "feature/T1.04")
        host.unreachable = True

        code = project.run(BoardView(project.root, console=project.console, host=host).show())

        assert code is ExitCode.SUCCESS
        assert "PR unknown" in project.ticket_line("T1.04")
        warning = f"The Git host {host.ID} could not be read: the pull request cells are unknown."
        assert warning in project.output()

    def test_a_damaged_claims_file_still_shows_the_board(self, make_project: Callable[..., BoardViewProject]) -> None:
        project = make_project()
        claims = project.root / ".git" / "hscaffold" / "claims.json"
        claims.parent.mkdir(parents=True)
        claims.write_text("not json", encoding="utf-8")

        code = project.run(BoardView(project.root, console=project.console).show())

        assert code is ExitCode.SUCCESS
        assert "T1.04" in project.columns()

    def test_a_roadmap_with_no_phase_page_says_so_and_succeeds(
        self, make_project: Callable[..., BoardViewProject]
    ) -> None:
        project = make_project(phases=False)

        code = project.run(BoardView(project.root, console=project.console).show())

        assert code is ExitCode.SUCCESS
        assert EMPTY_LINE in project.output()

    def test_a_malformed_roadmap_is_an_error(self, make_project: Callable[..., BoardViewProject]) -> None:
        project = make_project(malformed=True)

        code = project.run(BoardView(project.root, console=project.console).show())

        assert code is ExitCode.FAILURE
        assert ERROR_LINE in project.output()
        assert "T9.99" in project.output()

    def test_an_unknown_phase_is_a_usage_error(self, make_project: Callable[..., BoardViewProject]) -> None:
        project = make_project()

        code = project.run(BoardView(project.root, console=project.console).show(phase="P9"))

        assert code is ExitCode.USAGE
        assert "No phase P9 in the roadmap." in project.output()
        assert project.counts() == {}

    def test_the_view_reads_the_project_tool_without_a_worker_thread(self) -> None:
        module = inspect.getmodule(BoardView)

        assert module is not None
        assert "to_thread" not in inspect.getsource(module)
