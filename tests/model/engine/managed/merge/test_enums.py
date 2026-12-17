from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.managed.merge.enums import MergeHunkKind, OverlapChoice


class TestEnums:
    def test_the_hunk_kinds_have_their_values(self) -> None:
        assert MergeHunkKind.MERGED.value == "merged"
        assert MergeHunkKind.OVERLAP.value == "overlap"

    def test_the_overlap_choices_have_their_values(self) -> None:
        assert OverlapChoice.ENGINE.value == "engine"
        assert OverlapChoice.TEAM.value == "team"

    @pytest.mark.parametrize("enum", [MergeHunkKind, OverlapChoice])
    def test_the_members_are_sorted_by_name(self, enum: Type[StrEnum]) -> None:
        names: List[str] = [member.name for member in enum]
        assert names == sorted(names)
        assert len(names) == 2

    @pytest.mark.parametrize("enum", [MergeHunkKind, OverlapChoice])
    def test_every_value_is_kebab_case(self, enum: Type[StrEnum]) -> None:
        for member in enum:
            assert "_" not in member.value
            assert member.value == member.value.lower()

    @pytest.mark.parametrize("enum", [MergeHunkKind, OverlapChoice])
    def test_every_value_maps_to_exactly_one_member(self, enum: Type[StrEnum]) -> None:
        values: List[str] = [member.value for member in enum]
        assert len(set(values)) == len(values)
        assert len(enum.__members__) == len(values)

    @pytest.mark.parametrize("enum", [MergeHunkKind, OverlapChoice])
    def test_each_enum_is_a_string_enum(self, enum: Type[StrEnum]) -> None:
        assert issubclass(enum, StrEnum)

    def test_a_member_is_built_from_its_value(self) -> None:
        assert MergeHunkKind("overlap") is MergeHunkKind.OVERLAP
        assert OverlapChoice("team") is OverlapChoice.TEAM

    def test_an_unknown_hunk_kind_is_refused(self) -> None:
        with pytest.raises(ValueError, match="conflict"):
            MergeHunkKind("conflict")

    def test_an_unknown_overlap_choice_is_refused(self) -> None:
        with pytest.raises(ValueError, match="both"):
            OverlapChoice("both")
