from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.extension.pack.merge.enums import MergeKind


class TestEnums:
    def test_the_merge_kinds_have_their_values(self) -> None:
        assert MergeKind.GENERATED.value == "generated"
        assert MergeKind.LIST.value == "list"

    def test_the_merge_kind_has_exactly_its_pinned_members(self) -> None:
        assert [kind.name for kind in MergeKind] == ["GENERATED", "LIST"]

    def test_the_merge_kind_is_a_string_enum(self) -> None:
        assert issubclass(MergeKind, StrEnum)
        assert MergeKind("list") is MergeKind.LIST

    def test_the_merge_kind_is_unique(self) -> None:
        assert len({kind.value for kind in MergeKind}) == len(list(MergeKind))
        assert MergeKind.__members__ == {"GENERATED": MergeKind.GENERATED, "LIST": MergeKind.LIST}

    def test_every_value_is_kebab_case(self) -> None:
        assert all("_" not in kind.value and kind.value == kind.value.lower() for kind in MergeKind)
