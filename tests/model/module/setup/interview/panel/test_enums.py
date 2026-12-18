from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.module.setup.interview.panel.enums import FacilitationTechnique, PanelRole


class TestEnums:
    def test_facilitation_technique_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in FacilitationTechnique] == [
            ("ADVANCED_ELICITATION", "advanced-elicitation"),
            ("BRAINSTORMING", "brainstorming"),
            ("PRFAQ", "prfaq"),
            ("PROBE", "probe"),
        ]

    def test_panel_role_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in PanelRole] == [
            ("ANALYST", "analyst"),
            ("ARCHITECT", "architect"),
            ("PRODUCT_MANAGER", "product-manager"),
            ("PRODUCT_OWNER", "product-owner"),
            ("UX_DESIGNER", "ux-designer"),
        ]

    def test_both_enums_are_string_enums(self) -> None:
        assert issubclass(FacilitationTechnique, StrEnum)
        assert issubclass(PanelRole, StrEnum)

    def test_the_values_are_unique(self) -> None:
        for enum in (FacilitationTechnique, PanelRole):
            values = [member.value for member in enum]
            assert len(values) == len(set(values))

    def test_the_values_are_kebab_case(self) -> None:
        for enum in (FacilitationTechnique, PanelRole):
            for member in enum:
                assert "_" not in member.value
