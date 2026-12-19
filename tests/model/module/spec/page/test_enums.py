from __future__ import annotations

# First-party imports
from hscaffold.model.module.spec.page.enums import SpecPageVariant


class TestEnums:
    def test_the_list_variant_has_its_value(self) -> None:
        assert SpecPageVariant.LIST.value == "list"
        assert SpecPageVariant("list") is SpecPageVariant.LIST

    def test_the_variant_has_exactly_one_member(self) -> None:
        assert [member.name for member in SpecPageVariant] == ["LIST"]
