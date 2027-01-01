from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.fix.area.area import TicketArea


class TestTicketArea:
    @pytest.mark.parametrize("path", ["src/a/x.py", "src/a/deep/er/y.py"])
    def test_a_folder_area_holds_the_paths_below_it(self, path: str) -> None:
        assert TicketArea(["src/a/"]).holds(path) is True

    @pytest.mark.parametrize("path", ["src/ab/x.py", "src/a", "src/a.py", "other/src/a/x.py"])
    def test_a_folder_area_does_not_hold_what_only_shares_a_prefix(self, path: str) -> None:
        assert TicketArea(["src/a/"]).holds(path) is False

    def test_a_file_area_holds_the_file_itself(self) -> None:
        assert TicketArea(["src/a.py"]).holds("src/a.py") is True

    @pytest.mark.parametrize("path", ["src/a.pyc", "src/a.py/x.py", "src/b.py", "a.py"])
    def test_a_file_area_holds_no_other_path(self, path: str) -> None:
        assert TicketArea(["src/a.py"]).holds(path) is False

    def test_any_of_the_areas_holds_a_path(self) -> None:
        area = TicketArea(["docs/", "conf/app.yaml"])

        assert area.holds("docs/guide.md") is True
        assert area.holds("conf/app.yaml") is True
        assert area.holds("conf/other.yaml") is False

    def test_paths_are_compared_case_sensitively(self) -> None:
        assert TicketArea(["src/a/"]).holds("SRC/a/x.py") is False

    @pytest.mark.parametrize(
        ("areas", "normalised"),
        [
            (["src\\a\\"], ["src/a/"]),
            (["./src/a/"], ["src/a/"]),
            ([".\\src\\a.py"], ["src/a.py"]),
            (["docs/", "./src/a.py"], ["docs/", "src/a.py"]),
        ],
    )
    def test_the_areas_are_normalised_in_the_given_order(self, areas: List[str], normalised: List[str]) -> None:
        assert TicketArea(areas).areas == normalised

    @pytest.mark.parametrize("path", ["src\\a\\x.py", "./src/a/x.py", ".\\src\\a\\x.py"])
    def test_the_path_is_normalised_the_same_way(self, path: str) -> None:
        assert TicketArea(["src/a/"]).holds(path) is True

    @pytest.mark.parametrize("path", ["src/a.py", "a.py", ""])
    def test_an_empty_list_holds_nothing(self, path: str) -> None:
        area = TicketArea([])

        assert area.areas == []
        assert area.holds(path) is False

    def test_the_star_and_empty_entries_are_left_out(self) -> None:
        assert TicketArea(["", "*", "docs/", "*", ""]).areas == ["docs/"]

    @pytest.mark.parametrize("areas", [["*"], [""], ["*", ""]])
    def test_areas_of_only_left_out_entries_hold_nothing(self, areas: List[str]) -> None:
        assert TicketArea(areas).holds("src/a.py") is False
