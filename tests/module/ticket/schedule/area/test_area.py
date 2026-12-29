from __future__ import annotations

from typing import List, Optional

import pytest

from hscaffold.model.module.ticket.schedule.kind.kind import AreaKind
from hscaffold.module.ticket.schedule.area.area import TicketAreas


class TestTicketAreas:
    @staticmethod
    def _kinds() -> List[AreaKind]:
        return [
            AreaKind(kind="front-end", label="Front end", pattern="frontend/"),
            AreaKind(kind="source", label="Source", pattern="src/"),
            AreaKind(kind="python-source", label="Python source", pattern="src/hscaffold/"),
        ]

    def test_the_area_of_everything_is_a_star(self) -> None:
        assert TicketAreas.ANY == "*"

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("src/a", ["src/a"]),
            ("src/b, src/a", ["src/a", "src/b"]),
            ("`src/a`, `src/b`", ["src/a", "src/b"]),
            (" ./src/a ", ["src/a"]),
            ("src/a/", ["src/a"]),
            ("`./src/a/`", ["src/a"]),
            ("src/a, src/a/, `src/a`", ["src/a"]),
            ("src/a,, ,src/b,", ["src/a", "src/b"]),
            ("*", ["*"]),
        ],
    )
    def test_the_areas_of_a_text_are_its_cleaned_distinct_paths_in_order(self, text: str, expected: List[str]) -> None:
        assert TicketAreas().areas(text) == expected

    @pytest.mark.parametrize("text", ["", "   ", ",", " , , ", "``"])
    def test_a_text_with_no_path_holds_every_area(self, text: str) -> None:
        assert TicketAreas().areas(text) == ["*"]

    @pytest.mark.parametrize(
        ("first", "second"),
        [
            (["src/a"], ["src/a"]),
            (["src/a"], ["src/a/b"]),
            (["src/a/b"], ["src/a"]),
            (["src/a"], ["src/a/b/c.py"]),
            (["docs", "src/a"], ["src/a/b", "tests"]),
            (["*"], ["src/a"]),
            (["src/a"], ["*"]),
            (["*"], ["*"]),
        ],
    )
    def test_areas_that_are_equal_or_nested_overlap(self, first: List[str], second: List[str]) -> None:
        assert TicketAreas().overlap(first, second) is True

    @pytest.mark.parametrize(
        ("first", "second"),
        [
            (["src/a"], ["src/b"]),
            (["src/a"], ["src/ab"]),
            (["src/ab"], ["src/a"]),
            (["src/a/b"], ["src/a/c"]),
            (["docs", "src/a"], ["tests", "src/b"]),
        ],
    )
    def test_areas_on_different_segments_do_not_overlap(self, first: List[str], second: List[str]) -> None:
        assert TicketAreas().overlap(first, second) is False

    @pytest.mark.parametrize(
        ("area", "expected"),
        [
            ("frontend/backoffice", "front-end"),
            ("src/hscaffold/core", "source"),
            ("src/a", "source"),
        ],
    )
    def test_the_kind_of_an_area_is_the_first_whose_pattern_matches(self, area: str, expected: str) -> None:
        kind: Optional[AreaKind] = TicketAreas().kind(area, self._kinds())

        assert kind is not None
        assert kind.kind == expected

    @pytest.mark.parametrize("area", ["docs/specs", "tests/src/a"])
    def test_an_area_no_pattern_matches_from_its_start_has_no_kind(self, area: str) -> None:
        assert TicketAreas().kind(area, self._kinds()) is None

    def test_the_area_of_everything_has_no_kind_even_when_a_pattern_matches_it(self) -> None:
        kinds = [AreaKind(kind="any", label="Any", pattern=".*")]

        assert TicketAreas().kind("*", kinds) is None

    def test_no_kind_is_given_without_kinds(self) -> None:
        assert TicketAreas().kind("src/a", []) is None
