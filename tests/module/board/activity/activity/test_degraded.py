from __future__ import annotations

# Standard library imports
import json
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from tests.module.board.activity.activity.helpers import TeamProject

ERROR_LINE = "The board cannot be read: no cache and no tool."
NO_TEAM_LINE = "No people are named in harness.yaml. Add them with: hscaffold team add"


class TestDegradedTeamScreen:
    def test_an_unreachable_host_leaves_the_pull_requests_unknown_and_succeeds(
        self, make_project: Callable[..., TeamProject]
    ) -> None:
        project = make_project()
        project.host.unreachable = True

        code = project.show()

        assert code is ExitCode.SUCCESS
        assert "  review T1.02 Settings  claimed 1 day  PR ?" in project.block("ana")
        assert f"The Git host {project.host.ID} could not be read" in project.output()
        assert "synced 2 min ago" in project.output()

    def test_an_unreachable_tool_shows_the_cache_with_a_warning(self, make_project: Callable[..., TeamProject]) -> None:
        project = make_project()
        project.tool.unreachable = True

        code = project.show(sync=True)

        assert code is ExitCode.SUCCESS
        assert "github-projects could not be read. Showing the cache" in project.output()
        assert project.block("chi") == ["  nothing claimed"]

    @pytest.mark.parametrize("tool", ["github-projects", "none"])
    def test_no_cache_and_no_tool_read_says_the_board_cannot_be_read(
        self, make_project: Callable[..., TeamProject], tool: str
    ) -> None:
        project = make_project(tool=tool, cached=False)

        code = project.show()

        assert code is ExitCode.FAILURE
        assert ERROR_LINE in project.output()
        assert "Ana Martin" not in project.output()

    def test_a_damaged_claims_file_still_shows_the_people(self, make_project: Callable[..., TeamProject]) -> None:
        project = make_project()
        claims = project.root / ".git" / "hscaffold" / "claims.json"
        claims.write_text("not json", encoding="utf-8")

        code = project.show()

        assert code is ExitCode.SUCCESS
        assert project.block("ana") == ["  nothing claimed"]

    def test_no_team_section_prints_the_board_and_says_no_people_are_named(
        self, make_project: Callable[..., TeamProject]
    ) -> None:
        project = make_project(team=False)
        project.run(project.board().show())
        board = project.output()
        project.stream.seek(0)
        project.stream.truncate()

        code = project.show()

        assert code is ExitCode.SUCCESS
        assert project.output().startswith(board)
        assert NO_TEAM_LINE in project.output()[len(board) :]

    def test_no_team_section_as_json_prints_only_the_board(self, make_project: Callable[..., TeamProject]) -> None:
        project = make_project(team=False)

        code = project.show(as_json=True)

        assert code is ExitCode.SUCCESS
        assert "phases" in json.loads(project.output())
        assert NO_TEAM_LINE not in project.output()
