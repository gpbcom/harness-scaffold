from __future__ import annotations

# Standard library imports
from typing import Optional, Tuple, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.people.line.line import PeopleLine

BLOCK = (
    "project:\n"
    "  name: acme\n"
    "team:\n"
    "  people:\n"
    "  - id: ada\n"
    "    name: Ada\n"
    "    git-account: ada-l\n"
    "    roles:\n"
    "    - lead\n"
    "  - id: bob\n"
    "    git-account: bob-b\n"
    "  roles:\n"
    "  - name: lead\n"
)


class TestPeopleLine:
    @pytest.mark.parametrize(
        ("location", "line"),
        [
            (("project",), 1),
            (("team",), 3),
            (("team", "people"), 4),
            (("project", "name"), 2),
            (("team", "people", 0), 5),
            (("team", "people", 1), 10),
            (("team", "people", 0, "git-account"), 7),
            (("team", "people", 1, "git-account"), 11),
            (("team", "people", 0, "roles"), 8),
            (("team", "people", 0, "roles", 0), 9),
            (("team", "roles", 0, "name"), 13),
        ],
    )
    def test_a_key_or_a_list_item_gives_its_own_line(self, location: Tuple[Union[str, int], ...], line: int) -> None:
        assert PeopleLine().find(BLOCK, location) == line

    def test_flow_style_gives_the_line_of_the_item(self) -> None:
        text = "team:\n  people: [\n    {id: ada, git-account: a},\n    {id: bob, git-account: b}\n  ]\n"
        finder = PeopleLine()
        assert finder.find(text, ("team", "people")) == 2
        assert finder.find(text, ("team", "people", 0)) == 3
        assert finder.find(text, ("team", "people", 1)) == 4
        assert finder.find(text, ("team", "people", 1, "git-account")) == 4

    def test_comments_and_blank_lines_are_counted(self) -> None:
        text = "# the team\n\nteam:\n  # who\n\n  people:\n\n  # first\n  - id: ada\n"
        finder = PeopleLine()
        assert finder.find(text, ("team", "people")) == 6
        assert finder.find(text, ("team", "people", 0)) == 9
        assert finder.find(text, ("team", "people", 0, "id")) == 9

    def test_crlf_line_ends_give_the_same_lines(self) -> None:
        text = BLOCK.replace("\n", "\r\n")
        assert PeopleLine().find(text, ("team", "people", 1, "git-account")) == 11

    @pytest.mark.parametrize(
        ("location", "line"),
        [
            (("team", "people", 5), 4),
            (("team", "people", 0, "email"), 5),
            (("team", "people", 0, "roles", 3), 8),
            (("team", "approvers", "plan"), 3),
            (("project", "name", "deeper"), 2),
        ],
    )
    def test_a_missing_step_gives_the_line_of_the_last_step_found(
        self, location: Tuple[Union[str, int], ...], line: int
    ) -> None:
        assert PeopleLine().find(BLOCK, location) == line

    def test_a_missing_first_step_gives_none(self) -> None:
        assert PeopleLine().find(BLOCK, ("colour",)) is None

    def test_an_empty_location_gives_none(self) -> None:
        assert PeopleLine().find(BLOCK, ()) is None

    @pytest.mark.parametrize("text", ["", "\n\n", "# only a comment\n"])
    def test_a_text_that_holds_no_yaml_node_gives_none(self, text: str) -> None:
        result: Optional[int] = PeopleLine().find(text, ("team",))
        assert result is None
