from __future__ import annotations

from typing import List, Tuple

import pytest

from hscaffold.module.spec.impact.search.search import IdSearch
from hscaffold.module.spec.tree.tree import SpecTree


class TestIdSearch:
    def test_an_id_on_one_line_gives_that_line(self) -> None:
        assert IdSearch(["BR-F4-01"]).in_text("a\nsee BR-F4-01 here\nb") == [(2, ["BR-F4-01"])]

    def test_an_id_on_several_lines_gives_each_line(self) -> None:
        text = "BR-F4-01\nnothing\nBR-F4-01"
        assert IdSearch(["BR-F4-01"]).in_text(text) == [(1, ["BR-F4-01"]), (3, ["BR-F4-01"])]

    def test_an_id_twice_on_one_line_gives_one_entry(self) -> None:
        assert IdSearch(["BR-F4-01"]).in_text("BR-F4-01 and BR-F4-01") == [(1, ["BR-F4-01"])]

    def test_two_ids_on_one_line_are_in_the_order_asked(self) -> None:
        search = IdSearch(["D29", "BR-F4-01"])
        assert search.in_text("BR-F4-01 then D29") == [(1, ["D29", "BR-F4-01"])]

    def test_lines_count_from_one_and_the_last_line_needs_no_line_end(self) -> None:
        assert IdSearch(["D29"]).in_text("x\ny\nD29") == [(3, ["D29"])]

    def test_a_line_end_after_the_last_line_adds_no_line(self) -> None:
        assert IdSearch(["D29"]).in_text("D29\n") == [(1, ["D29"])]

    @pytest.mark.parametrize(
        ("spec_id", "text"),
        [
            ("BR-F4-01", "BR-F4-011"),
            ("BR-F4-01", "BR-F4-01-x"),
            ("BR-F4-01", "XBR-F4-01"),
            ("BR-F4-01", "BR-F4-01.2"),
            ("BR-F4-01", "br-f4-01"),
            ("D29", "D290"),
            ("D29", "D29.1"),
        ],
    )
    def test_text_that_only_looks_like_the_id_does_not_match(self, spec_id: str, text: str) -> None:
        assert IdSearch([spec_id]).in_text(text) == []

    @pytest.mark.parametrize(
        "text",
        ["(BR-F4-01)", "BR-F4-01, and more", "It is BR-F4-01. Next sentence.", "[BR-F4-01]", "BR-F4-01."],
    )
    def test_the_id_in_brackets_before_a_comma_or_a_full_stop_matches(self, text: str) -> None:
        assert IdSearch(["BR-F4-01"]).in_text(text) == [(1, ["BR-F4-01"])]

    @pytest.mark.parametrize("text", ["", "nothing here\nat all"])
    def test_a_text_without_an_asked_id_gives_an_empty_list(self, text: str) -> None:
        assert IdSearch(["BR-F4-01"]).in_text(text) == []

    def test_the_pattern_is_built_from_the_spec_tree_bounds(self) -> None:
        search = IdSearch(["D29", "BR-F4-01"])
        assert search.spec_ids == ["D29", "BR-F4-01"]
        assert search.pattern.startswith(SpecTree.BEFORE)
        assert search.pattern.endswith(SpecTree.AFTER)

    def test_grouped_groups_sorts_and_keeps_each_id_once(self) -> None:
        found: List[Tuple[int, str]] = [(5, "B"), (2, "A"), (5, "A"), (5, "B"), (2, "A")]
        assert IdSearch(["A", "B"]).grouped(found) == [(2, ["A"]), (5, ["A", "B"])]

    def test_grouped_of_nothing_is_empty(self) -> None:
        assert IdSearch(["A"]).grouped([]) == []
