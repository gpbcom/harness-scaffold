from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Dict, List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.board.release.enums import ChangeKind, ReleaseOutcome, ReleaseState

PINNED: Dict[Type[StrEnum], List[str]] = {
    ChangeKind: ["bugfix", "feature", "hotfix", "other", "release"],
    ReleaseState: ["failed", "merged", "published", "requested", "returned", "tagged", "testing", "written"],
    ReleaseOutcome: ["failed", "passed"],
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
        for member in kind:
            assert "_" not in member.value
            assert member.value == member.value.lower()

    @pytest.mark.parametrize("kind", list(PINNED))
    def test_the_members_are_sorted_by_name(self, kind: Type[StrEnum]) -> None:
        names = [member.name for member in kind]

        assert names == sorted(names)
