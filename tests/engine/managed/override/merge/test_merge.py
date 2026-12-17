from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.override.merge.exception import SEMergeChoicesInvalid
from hscaffold.engine.managed.override.merge.merge import ThreeWayMerge
from hscaffold.model.engine.managed.merge.enums import MergeHunkKind, OverlapChoice


class TestThreeWayMerge:
    @staticmethod
    def numbered(count: int, changed: Optional[Dict[int, str]] = None) -> str:
        """Build a text of ``count`` lines, ``line N``, with some lines replaced."""
        replaced = changed or {}
        return "".join(f"{replaced.get(number, f'line {number}')}\n" for number in range(1, count + 1))

    def test_distant_changes_make_two_merged_hunks_and_resolve_holds_both(self) -> None:
        base = self.numbered(25)
        team = self.numbered(25, {3: "team 3"})
        engine = self.numbered(25, {20: "engine 20"})
        merger = ThreeWayMerge()
        result = merger.merge("a.md", base, team, engine)
        assert [hunk.kind for hunk in result.hunks] == [MergeHunkKind.MERGED, MergeHunkKind.MERGED]
        assert [hunk.start_line for hunk in result.hunks] == [3, 20]
        assert not result.has_overlap
        assert merger.resolve(result) == self.numbered(25, {3: "team 3", 20: "engine 20"})

    def test_the_path_is_kept(self) -> None:
        assert ThreeWayMerge().merge("docs/a.md", "x\n", "x\n", "x\n").path == "docs/a.md"

    def test_both_changing_a_line_differently_is_one_overlap_with_both_sides(self) -> None:
        result = ThreeWayMerge().merge(
            "a.md", self.numbered(5), self.numbered(5, {3: "team"}), self.numbered(5, {3: "engine"})
        )
        assert result.has_overlap
        assert len(result.overlaps) == 1
        hunk = result.overlaps[0]
        assert hunk.kind == MergeHunkKind.OVERLAP
        assert hunk.start_line == 3
        assert hunk.base_lines == ["line 3\n"]
        assert hunk.team_lines == ["team\n"]
        assert hunk.engine_lines == ["engine\n"]

    def test_an_overlap_resolves_to_the_team_without_a_choice(self) -> None:
        merger = ThreeWayMerge()
        result = merger.merge(
            "a.md", self.numbered(25), self.numbered(25, {3: "team", 20: "t20"}), self.numbered(25, {3: "eng"})
        )
        assert merger.resolve(result) == self.numbered(25, {3: "team", 20: "t20"})

    def test_an_overlap_resolves_to_the_engine_when_chosen_and_other_regions_are_merged(self) -> None:
        merger = ThreeWayMerge()
        base = self.numbered(25)
        team = self.numbered(25, {3: "team", 10: "team 10"})
        engine = self.numbered(25, {3: "eng", 20: "eng 20"})
        result = merger.merge("a.md", base, team, engine)
        resolved = merger.resolve(result, [OverlapChoice.ENGINE])
        assert resolved == self.numbered(25, {3: "eng", 10: "team 10", 20: "eng 20"})

    def test_a_team_choice_keeps_the_team_lines(self) -> None:
        merger = ThreeWayMerge()
        result = merger.merge("a.md", self.numbered(5), self.numbered(5, {3: "team"}), self.numbered(5, {3: "eng"}))
        assert merger.resolve(result, [OverlapChoice.TEAM]) == self.numbered(5, {3: "team"})

    def test_a_missing_choice_defaults_to_the_team_for_the_later_overlap(self) -> None:
        merger = ThreeWayMerge()
        base = self.numbered(25)
        result = merger.merge(
            "a.md", base, self.numbered(25, {3: "t3", 20: "t20"}), self.numbered(25, {3: "e3", 20: "e20"})
        )
        assert len(result.overlaps) == 2
        assert merger.resolve(result, [OverlapChoice.ENGINE]) == self.numbered(25, {3: "e3", 20: "t20"})

    def test_the_identical_change_is_one_merged_hunk_without_overlap(self) -> None:
        merger = ThreeWayMerge()
        result = merger.merge("a.md", self.numbered(5), self.numbered(5, {3: "same"}), self.numbered(5, {3: "same"}))
        assert [hunk.kind for hunk in result.hunks] == [MergeHunkKind.MERGED]
        assert not result.has_overlap
        assert merger.resolve(result) == self.numbered(5, {3: "same"})

    def test_a_team_equal_to_the_base_resolves_to_the_engine(self) -> None:
        merger = ThreeWayMerge()
        base = self.numbered(6)
        engine = self.numbered(6, {2: "eng", 5: "eng 5"})
        assert merger.resolve(merger.merge("a.md", base, base, engine)) == engine

    def test_an_engine_equal_to_the_base_resolves_to_the_team(self) -> None:
        merger = ThreeWayMerge()
        base = self.numbered(6)
        team = self.numbered(6, {2: "team"})
        assert merger.resolve(merger.merge("a.md", base, team, base)) == team

    def test_three_equal_texts_have_no_hunk(self) -> None:
        merger = ThreeWayMerge()
        result = merger.merge("a.md", self.numbered(4), self.numbered(4), self.numbered(4))
        assert result.hunks == []
        assert merger.resolve(result) == self.numbered(4)

    def test_a_team_insertion_at_the_start_is_a_hunk_at_line_one(self) -> None:
        merger = ThreeWayMerge()
        base = self.numbered(5)
        team = "header\n" + base
        result = merger.merge("a.md", base, team, base)
        assert result.hunks[0].start_line == 1
        assert result.hunks[0].base_lines == []
        assert result.hunks[0].team_lines == ["header\n"]
        assert merger.resolve(result) == team

    def test_an_engine_insertion_at_the_end_starts_after_the_last_line(self) -> None:
        merger = ThreeWayMerge()
        base = self.numbered(5)
        engine = base + "footer\n"
        result = merger.merge("a.md", base, base, engine)
        assert result.hunks[0].start_line == 6
        assert result.hunks[0].engine_lines == ["footer\n"]
        assert merger.resolve(result) == engine

    def test_insertions_at_the_start_and_the_end_by_different_sides_are_both_kept(self) -> None:
        merger = ThreeWayMerge()
        base = self.numbered(5)
        result = merger.merge("a.md", base, "top\n" + base, base + "bottom\n")
        assert not result.has_overlap
        assert merger.resolve(result) == "top\n" + base + "bottom\n"

    def test_both_inserting_at_the_same_point_differently_is_an_overlap(self) -> None:
        merger = ThreeWayMerge()
        base = self.numbered(5)
        result = merger.merge("a.md", base, "team\n" + base, "engine\n" + base)
        assert result.has_overlap
        assert merger.resolve(result) == "team\n" + base
        assert merger.resolve(result, [OverlapChoice.ENGINE]) == "engine\n" + base

    def test_a_team_deletion_and_an_engine_change_elsewhere_are_merged(self) -> None:
        merger = ThreeWayMerge()
        base = self.numbered(25)
        team = base.replace("line 3\n", "")
        engine = self.numbered(25, {20: "eng"})
        result = merger.merge("a.md", base, team, engine)
        assert not result.has_overlap
        assert merger.resolve(result) == self.numbered(25, {20: "eng"}).replace("line 3\n", "")

    def test_a_deletion_against_a_change_of_the_same_line_is_an_overlap(self) -> None:
        merger = ThreeWayMerge()
        base = self.numbered(5)
        result = merger.merge("a.md", base, base.replace("line 3\n", ""), self.numbered(5, {3: "eng"}))
        assert len(result.overlaps) == 1
        assert merger.resolve(result) == base.replace("line 3\n", "")
        assert merger.resolve(result, [OverlapChoice.ENGINE]) == self.numbered(5, {3: "eng"})

    def test_empty_texts_merge_to_an_empty_text(self) -> None:
        merger = ThreeWayMerge()
        result = merger.merge("a.md", "", "", "")
        assert result.hunks == []
        assert merger.resolve(result) == ""

    def test_an_empty_base_with_one_side_adding_text_resolves_to_that_text(self) -> None:
        merger = ThreeWayMerge()
        result = merger.merge("a.md", "", "", "new\n")
        assert merger.resolve(result) == "new\n"
        assert result.hunks[0].start_line == 1

    @pytest.mark.parametrize("newline", ["\r\n", "\r"])
    def test_other_line_ends_are_normalised_in_the_stored_texts(self, newline: str) -> None:
        merger = ThreeWayMerge()
        base = "a\nb\nc\n"
        team = base.replace("\n", newline)
        engine = "a\nb\nc\nd\n".replace("\n", newline)
        result = merger.merge("a.md", base, team, engine)
        assert result.team_text == base
        assert result.engine_text == "a\nb\nc\nd\n"
        assert result.base_text == base
        assert merger.resolve(result) == "a\nb\nc\nd\n"

    def test_a_leading_byte_order_mark_is_stripped_from_the_three_texts(self) -> None:
        result = ThreeWayMerge().merge("a.md", "﻿a\n", "﻿a\n", "﻿a\nb\n")
        assert result.base_text == "a\n"
        assert result.team_text == "a\n"
        assert result.engine_text == "a\nb\n"

    def test_the_same_inputs_give_an_equal_merge(self) -> None:
        args = ("a.md", self.numbered(25), self.numbered(25, {3: "t", 10: "t"}), self.numbered(25, {3: "e", 20: "e"}))
        assert ThreeWayMerge().merge(*args) == ThreeWayMerge().merge(*args)

    def test_more_choices_than_overlaps_are_refused(self) -> None:
        merger = ThreeWayMerge()
        result = merger.merge("a.md", self.numbered(5), self.numbered(5, {3: "t"}), self.numbered(5, {3: "e"}))
        with pytest.raises(SEMergeChoicesInvalid):
            merger.resolve(result, [OverlapChoice.ENGINE, OverlapChoice.TEAM])

    def test_any_choice_with_no_overlap_is_refused(self) -> None:
        merger = ThreeWayMerge()
        result = merger.merge("a.md", self.numbered(5), self.numbered(5), self.numbered(5, {2: "e"}))
        with pytest.raises(SEMergeChoicesInvalid):
            merger.resolve(result, [OverlapChoice.TEAM])

    def test_unmerged_returns_the_engine_changes(self) -> None:
        merger = ThreeWayMerge()
        result = merger.merge("a.md", self.numbered(25), self.numbered(25, {3: "t"}), self.numbered(25, {20: "e"}))
        unmerged = merger.unmerged(result)
        assert unmerged == result.engine_changes
        assert [hunk.start_line for hunk in unmerged] == [20]

    def test_unmerged_has_nothing_when_the_engine_changed_nothing(self) -> None:
        merger = ThreeWayMerge()
        result = merger.merge("a.md", self.numbered(5), self.numbered(5, {2: "t"}), self.numbered(5))
        assert merger.unmerged(result) == []

    def test_the_hunks_are_sorted_by_start_line(self) -> None:
        result = ThreeWayMerge().merge(
            "a.md", self.numbered(25), self.numbered(25, {20: "t"}), self.numbered(25, {3: "e"})
        )
        starts: List[int] = [hunk.start_line for hunk in result.hunks]
        assert starts == sorted(starts)
