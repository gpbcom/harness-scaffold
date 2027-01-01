from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.panel.brief.role.exception import (
    SEInvalidPanelRoleBriefsException,
    SEPanelRoleBriefsInvalidBrief,
)
from hscaffold.model.module.setup.interview.panel.brief.role.role import PanelRoleBriefs
from hscaffold.model.module.setup.interview.panel.enums import PanelRole


def some_role_briefs() -> Dict[str, JsonValue]:
    return {member.value: f"Brief of {member.value}." for member in PanelRole}


class TestPanelRoleBriefs:
    def test_defaults(self) -> None:
        briefs = PanelRoleBriefs.model_validate(some_role_briefs())

        for member in PanelRole:
            assert briefs.brief_for_role(member) == f"Brief of {member.value}."

    def test_full_valid_construction(self) -> None:
        briefs = PanelRoleBriefs(
            analyst=" analyst. ",
            architect=" architect. ",
            product_manager=" product-manager. ",
            product_owner=" product-owner. ",
            ux_designer=" ux-designer. ",
        )

        assert briefs.analyst == "analyst."
        assert briefs.architect == "architect."
        assert briefs.product_manager == "product-manager."
        assert briefs.product_owner == "product-owner."
        assert briefs.ux_designer == "ux-designer."

    @pytest.mark.parametrize(
        ("member", "field"),
        [
            (PanelRole.ANALYST, "analyst"),
            (PanelRole.ARCHITECT, "architect"),
            (PanelRole.PRODUCT_MANAGER, "product_manager"),
            (PanelRole.PRODUCT_OWNER, "product_owner"),
            (PanelRole.UX_DESIGNER, "ux_designer"),
        ],
    )
    def test_each_member_is_read_from_its_own_field(self, member: PanelRole, field: str) -> None:
        briefs = PanelRoleBriefs.model_validate(some_role_briefs())

        assert briefs.brief_for_role(member) == getattr(briefs, field)

    @pytest.mark.parametrize("member", list(PanelRole))
    def test_none_becomes_the_default(self, member: PanelRole) -> None:
        data = some_role_briefs()
        data[member.value] = None

        with pytest.raises(SEPanelRoleBriefsInvalidBrief):
            PanelRoleBriefs.model_validate(data)

    @pytest.mark.parametrize("value", ["", "   ", 5, True, ["A brief."]])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        data = some_role_briefs()
        data[PanelRole.ANALYST.value] = value

        with pytest.raises(SEPanelRoleBriefsInvalidBrief):
            PanelRoleBriefs.model_validate(data)

    @pytest.mark.parametrize("member", list(PanelRole))
    def test_a_missing_member_is_refused(self, member: PanelRole) -> None:
        data = some_role_briefs()
        del data[member.value]

        with pytest.raises(ValidationError):
            PanelRoleBriefs.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = some_role_briefs()
        data["wizard"] = "A brief."

        with pytest.raises(ValidationError):
            PanelRoleBriefs.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        briefs = PanelRoleBriefs.model_validate(some_role_briefs())

        with pytest.raises(ValidationError):
            briefs.analyst = "Another."

    def test_round_trip(self) -> None:
        data = some_role_briefs()
        briefs = PanelRoleBriefs.model_validate(data)

        assert briefs.model_dump() == data
        assert PanelRoleBriefs.model_validate(briefs.model_dump()) == briefs
        assert PanelRoleBriefs.model_validate_json(briefs.model_dump_json()) == briefs

    def test_the_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEPanelRoleBriefsInvalidBrief, SEInvalidPanelRoleBriefsException)
        assert issubclass(SEInvalidPanelRoleBriefsException, SEInvalidModelException)
