from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.panel.brief.brief import PanelBriefs
from hscaffold.model.module.setup.interview.panel.brief.exception import (
    SEInvalidPanelBriefsException,
    SEPanelBriefsInvalidRoles,
    SEPanelBriefsInvalidTechniques,
)
from hscaffold.model.module.setup.interview.panel.enums import FacilitationTechnique, PanelRole


def some_briefs() -> Dict[str, JsonValue]:
    return {
        "roles": {role.value: f"Brief of the {role.value}." for role in PanelRole},
        "techniques": {technique.value: f"Brief of {technique.value}." for technique in FacilitationTechnique},
    }


class TestPanelBriefs:
    def test_defaults(self) -> None:
        briefs = PanelBriefs.model_validate(some_briefs())

        assert set(briefs.roles) == set(PanelRole)
        assert set(briefs.techniques) == set(FacilitationTechnique)
        assert briefs.roles[PanelRole.ANALYST] == "Brief of the analyst."
        assert briefs.techniques[FacilitationTechnique.PROBE] == "Brief of probe."

    def test_full_valid_construction(self) -> None:
        data = some_briefs()
        data["roles"] = {role: f"  Brief of {role.value}.\n" for role in PanelRole}
        data["techniques"] = {technique: " Brief. " for technique in FacilitationTechnique}

        briefs = PanelBriefs.model_validate(data)

        assert briefs.roles[PanelRole.UX_DESIGNER] == "Brief of ux-designer."
        assert briefs.techniques[FacilitationTechnique.PRFAQ] == "Brief."

    @pytest.mark.parametrize("field", ["roles", "techniques"])
    def test_none_becomes_the_default(self, field: str) -> None:
        data = some_briefs()
        data[field] = None

        with pytest.raises((SEPanelBriefsInvalidRoles, SEPanelBriefsInvalidTechniques)):
            PanelBriefs.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("roles", "analyst", SEPanelBriefsInvalidRoles),
            ("roles", [], SEPanelBriefsInvalidRoles),
            ("roles", {}, SEPanelBriefsInvalidRoles),
            ("roles", {"wizard": "A brief."}, SEPanelBriefsInvalidRoles),
            ("roles", {role.value: "" for role in PanelRole}, SEPanelBriefsInvalidRoles),
            ("roles", {role.value: "   " for role in PanelRole}, SEPanelBriefsInvalidRoles),
            ("roles", {role.value: 5 for role in PanelRole}, SEPanelBriefsInvalidRoles),
            ("roles", {role.value: True for role in PanelRole}, SEPanelBriefsInvalidRoles),
            ("techniques", "probe", SEPanelBriefsInvalidTechniques),
            ("techniques", [], SEPanelBriefsInvalidTechniques),
            ("techniques", {}, SEPanelBriefsInvalidTechniques),
            ("techniques", {"wizard": "A brief."}, SEPanelBriefsInvalidTechniques),
            (
                "techniques",
                {technique.value: "" for technique in FacilitationTechnique},
                SEPanelBriefsInvalidTechniques,
            ),
            ("techniques", {technique.value: 5 for technique in FacilitationTechnique}, SEPanelBriefsInvalidTechniques),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = some_briefs()
        data[field] = value

        with pytest.raises(exception):
            PanelBriefs.model_validate(data)

    @pytest.mark.parametrize("role", list(PanelRole))
    def test_a_missing_role_is_refused(self, role: PanelRole) -> None:
        data = some_briefs()
        roles = dict(data["roles"])  # type: ignore[arg-type]
        del roles[role.value]
        data["roles"] = roles

        with pytest.raises(SEPanelBriefsInvalidRoles):
            PanelBriefs.model_validate(data)

    @pytest.mark.parametrize("technique", list(FacilitationTechnique))
    def test_a_missing_technique_is_refused(self, technique: FacilitationTechnique) -> None:
        data = some_briefs()
        techniques = dict(data["techniques"])  # type: ignore[arg-type]
        del techniques[technique.value]
        data["techniques"] = techniques

        with pytest.raises(SEPanelBriefsInvalidTechniques):
            PanelBriefs.model_validate(data)

    @pytest.mark.parametrize("exception", [SEPanelBriefsInvalidRoles, SEPanelBriefsInvalidTechniques])
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPanelBriefsException)
        assert issubclass(SEInvalidPanelBriefsException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = some_briefs()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            PanelBriefs.model_validate(data)

    def test_round_trip(self) -> None:
        briefs = PanelBriefs.model_validate(some_briefs())

        dumped = briefs.model_dump(mode="json")

        assert PanelBriefs.model_validate(dumped) == briefs
