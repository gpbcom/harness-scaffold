from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.panel.brief.brief import PanelBriefs
from hscaffold.model.module.setup.interview.panel.brief.exception import (
    SEInvalidPanelBriefsException,
    SEPanelBriefsInvalidRoles,
    SEPanelBriefsInvalidTechniques,
)
from hscaffold.model.module.setup.interview.panel.brief.role.role import PanelRoleBriefs
from hscaffold.model.module.setup.interview.panel.brief.technique.technique import PanelTechniqueBriefs
from hscaffold.model.module.setup.interview.panel.enums import FacilitationTechnique, PanelRole


def some_briefs() -> Dict[str, JsonValue]:
    return {
        "roles": {role.value: f"Brief of the {role.value}." for role in PanelRole},
        "techniques": {technique.value: f"Brief of {technique.value}." for technique in FacilitationTechnique},
    }


class TestPanelBriefs:
    def test_defaults(self) -> None:
        briefs = PanelBriefs.model_validate(some_briefs())

        assert isinstance(briefs.roles, PanelRoleBriefs)
        assert isinstance(briefs.techniques, PanelTechniqueBriefs)
        assert briefs.roles.brief_for_role(PanelRole.ANALYST) == "Brief of the analyst."
        assert briefs.techniques.brief_for_technique(FacilitationTechnique.PROBE) == "Brief of probe."

    def test_full_valid_construction(self) -> None:
        data = some_briefs()
        data["roles"] = {role: f"  Brief of {role.value}.\n" for role in PanelRole}
        data["techniques"] = {technique: " Brief. " for technique in FacilitationTechnique}

        briefs = PanelBriefs.model_validate(data)

        assert briefs.roles.ux_designer == "Brief of ux-designer."
        assert briefs.techniques.prfaq == "Brief."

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
            ("roles", {**{role.value: "A." for role in PanelRole}, "wizard": "B."}, SEPanelBriefsInvalidRoles),
            (
                "techniques",
                {**{technique.value: "A." for technique in FacilitationTechnique}, "wizard": "B."},
                SEPanelBriefsInvalidTechniques,
            ),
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

    def test_the_briefs_are_accepted_as_models_and_as_their_dumps(self) -> None:
        briefs = PanelBriefs.model_validate(some_briefs())
        dumps = {"roles": briefs.roles.model_dump(), "techniques": briefs.techniques.model_dump()}

        assert PanelBriefs(roles=briefs.roles, techniques=briefs.techniques) == briefs
        assert PanelBriefs.model_validate(dumps) == briefs

    def test_the_briefs_are_dumped_as_the_mappings_of_the_file(self) -> None:
        data = some_briefs()
        briefs = PanelBriefs.model_validate(data)

        assert briefs.model_dump() == data
        assert briefs.model_dump(mode="json", by_alias=True) == data
        assert briefs.model_dump_json() == json.dumps(data, separators=(",", ":"))

    def test_the_shipped_catalogue_is_read_and_dumped_back_unchanged(self) -> None:
        written = AppConfigFile().section("interview-briefs")

        dumped = PanelBriefs.model_validate(written).model_dump(mode="json", by_alias=True)

        assert json.dumps(dumped) == json.dumps(written)
