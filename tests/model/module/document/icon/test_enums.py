from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Dict, List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.document.icon.enums import DocumentIconGroup

PINNED: Dict[Type[StrEnum], List[str]] = {
    DocumentIconGroup: ["kind", "navigation", "section", "state"],
}


class TestEnums:
    @pytest.mark.parametrize("kind", list(PINNED))
    def test_each_enum_has_its_pinned_values_in_order(self, kind: Type[StrEnum]) -> None:
        assert [member.value for member in kind] == PINNED[kind]

    @pytest.mark.parametrize("kind", list(PINNED))
    def test_a_member_is_built_from_its_value(self, kind: Type[StrEnum]) -> None:
        for value in PINNED[kind]:
            assert kind(value) == value

    @pytest.mark.parametrize("kind", list(PINNED))
    def test_an_unknown_value_is_refused(self, kind: Type[StrEnum]) -> None:
        with pytest.raises(ValueError, match="no-such-value"):
            kind("no-such-value")

    @pytest.mark.parametrize("kind", list(PINNED))
    def test_every_value_is_kebab_case(self, kind: Type[StrEnum]) -> None:
        assert all("_" not in member.value and member.value == member.value.lower() for member in kind)

    @pytest.mark.parametrize("kind", list(PINNED))
    def test_the_values_are_unique(self, kind: Type[StrEnum]) -> None:
        values = [member.value for member in kind]
        assert len(values) == len(set(values))
        assert len(kind.__members__) == len(values)
