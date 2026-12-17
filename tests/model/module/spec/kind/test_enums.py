from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.kind.enums import SpecOwnerKind


class TestEnums:
    @pytest.mark.parametrize(
        ("member", "value"),
        [
            (SpecOwnerKind.FUNCTIONAL, "functional"),
            (SpecOwnerKind.NONE, "none"),
            (SpecOwnerKind.TECHNICAL, "technical"),
        ],
    )
    def test_each_owner_kind_has_its_kebab_case_value(self, member: SpecOwnerKind, value: str) -> None:
        assert member.value == value
        assert SpecOwnerKind(value) is member

    def test_the_owner_kind_has_exactly_its_pinned_members(self) -> None:
        assert [member.value for member in SpecOwnerKind] == ["functional", "none", "technical"]

    def test_an_unknown_owner_kind_is_refused(self) -> None:
        with pytest.raises(ValueError, match="product"):
            SpecOwnerKind("product")
