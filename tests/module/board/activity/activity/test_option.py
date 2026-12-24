from __future__ import annotations

# Standard library imports
import json
from typing import Callable, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from tests.module.board.activity.activity.helpers import TeamProject


class TestTeamOptions:
    def _keys(self, value: JsonValue) -> List[str]:
        if isinstance(value, dict):
            return list(value) + [key for item in value.values() for key in self._keys(item)]
        if isinstance(value, list):
            return [key for item in value for key in self._keys(item)]
        return []

    def test_one_person_is_shown_alone(self, make_project: Callable[..., TeamProject]) -> None:
        project = make_project()

        code = project.show(person="ben")

        assert code is ExitCode.SUCCESS
        assert project.block("ben") == ["  idle T1.04 Checks  claimed 6 days  released in 1 day"]
        assert not [line for line in project.lines() if line.startswith(("ana  ", "chi  "))]

    def test_an_unknown_person_is_refused(self, make_project: Callable[..., TeamProject]) -> None:
        project = make_project()

        code = project.show(person="zed")

        assert code is ExitCode.USAGE
        assert "No person zed in team.people." in project.output()
        assert "Ana Martin" not in project.output()

    def test_json_holds_the_people_the_unknown_claims_and_the_approvals_with_kebab_case_keys(
        self, make_project: Callable[..., TeamProject]
    ) -> None:
        project = make_project()

        code = project.show(as_json=True)

        assert code is ExitCode.SUCCESS
        shown = json.loads(project.output())
        assert {"people", "unknown", "approvals", "may-start"} <= set(shown)
        assert [person["person-id"] for person in shown["people"]] == ["ana", "ben", "chi"]
        assert [ticket["roadmap-id"] for ticket in shown["people"][0]["tickets"]] == ["T1.01", "T1.02", "T1.03"]
        assert shown["unknown"] == []
        assert sorted((line["kind"], line["ticket"]) for line in shown["approvals"]) == [
            ("plan", "T1.03"),
            ("push", "T1.02"),
        ]
        assert shown["may-start"] == ["T2.01"]
        assert not [key for key in self._keys(shown) if "_" in key]

    def test_entry_without_the_team_options_hands_over_to_the_board(
        self, make_project: Callable[..., TeamProject]
    ) -> None:
        project = make_project()
        project.run(project.board().show())
        board = project.output()
        project.stream.seek(0)
        project.stream.truncate()
        codes: List[int] = []

        project.activity().entry(None, codes.append, False, None, False, False, None)

        assert codes == [int(ExitCode.SUCCESS)]
        assert project.output() == board

    @pytest.mark.parametrize(("team", "person"), [(True, None), (False, "ben"), (True, "ben")])
    def test_entry_with_a_team_option_shows_who_works_on_what_and_leaves_with_the_code(
        self, make_project: Callable[..., TeamProject], team: bool, person: Optional[str]
    ) -> None:
        project = make_project()
        codes: List[int] = []

        project.activity().entry(None, codes.append, False, None, False, team, person)

        assert codes == [int(ExitCode.SUCCESS)]
        assert "ben  Ben Roux  developer" in project.lines()
        assert project.porcelain() == ""

    def test_entry_leaves_with_the_usage_code_for_an_unknown_person(
        self, make_project: Callable[..., TeamProject]
    ) -> None:
        project = make_project()
        codes: List[int] = []

        project.activity().entry(None, codes.append, False, None, False, True, "zed")

        assert codes == [int(ExitCode.USAGE)]

    def test_entry_with_a_subcommand_prints_nothing(self, make_project: Callable[..., TeamProject]) -> None:
        project = make_project()
        codes: List[int] = []

        project.activity().entry("create", codes.append, False, None, False, True, None)

        assert codes == []
        assert project.output() == ""
