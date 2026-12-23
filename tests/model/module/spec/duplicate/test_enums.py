from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import List, Tuple, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.duplicate.enums import DuplicateKind, DuplicateReason, DuplicateStatus


class TestEnums:
    @pytest.mark.parametrize(
        ("enum", "members"),
        [
            (DuplicateKind, [("ENTITY", "entity"), ("PERSONA", "persona")]),
            (
                DuplicateReason,
                [("ALIAS", "alias"), ("FIELDS", "fields"), ("NAME", "name"), ("USE_CASES", "use-cases")],
            ),
            (DuplicateStatus, [("CLEARED", "cleared"), ("CONFIRMED", "confirmed"), ("POSSIBLE", "possible")]),
        ],
    )
    def test_an_enum_has_its_members_in_order(self, enum: Type[StrEnum], members: List[Tuple[str, str]]) -> None:
        assert [(member.name, member.value) for member in enum] == members

    @pytest.mark.parametrize("enum", [DuplicateKind, DuplicateReason, DuplicateStatus])
    def test_no_member_is_an_alias_of_another(self, enum: Type[StrEnum]) -> None:
        assert len(enum.__members__) == len({member.value for member in enum})

    @pytest.mark.parametrize(
        ("enum", "value"),
        [(DuplicateKind, "persona"), (DuplicateReason, "use-cases"), (DuplicateStatus, "possible")],
    )
    def test_a_member_is_built_from_its_value(self, enum: Type[StrEnum], value: str) -> None:
        assert enum(value) == value

    @pytest.mark.parametrize("enum", [DuplicateKind, DuplicateReason, DuplicateStatus])
    def test_an_unknown_value_is_refused(self, enum: Type[StrEnum]) -> None:
        with pytest.raises(ValueError, match="nothing"):
            enum("nothing")

    @pytest.mark.parametrize("enum", [DuplicateKind, DuplicateReason, DuplicateStatus])
    def test_a_value_holds_no_underscore(self, enum: Type[StrEnum]) -> None:
        assert all("_" not in member.value for member in enum)
