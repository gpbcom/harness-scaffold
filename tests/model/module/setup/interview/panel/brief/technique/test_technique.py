from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.panel.brief.technique.exception import (
    SEInvalidPanelTechniqueBriefsException,
    SEPanelTechniqueBriefsInvalidBrief,
)
from hscaffold.model.module.setup.interview.panel.brief.technique.technique import PanelTechniqueBriefs
from hscaffold.model.module.setup.interview.panel.enums import FacilitationTechnique


def some_technique_briefs() -> Dict[str, JsonValue]:
    return {member.value: f"Brief of {member.value}." for member in FacilitationTechnique}


class TestPanelTechniqueBriefs:
    def test_defaults(self) -> None:
        briefs = PanelTechniqueBriefs.model_validate(some_technique_briefs())

        for member in FacilitationTechnique:
            assert briefs.brief_for_technique(member) == f"Brief of {member.value}."

    def test_full_valid_construction(self) -> None:
        briefs = PanelTechniqueBriefs(
            advanced_elicitation=" advanced-elicitation. ",
            brainstorming=" brainstorming. ",
            prfaq=" prfaq. ",
            probe=" probe. ",
        )

        assert briefs.advanced_elicitation == "advanced-elicitation."
        assert briefs.brainstorming == "brainstorming."
        assert briefs.prfaq == "prfaq."
        assert briefs.probe == "probe."

    @pytest.mark.parametrize(
        ("member", "field"),
        [
            (FacilitationTechnique.ADVANCED_ELICITATION, "advanced_elicitation"),
            (FacilitationTechnique.BRAINSTORMING, "brainstorming"),
            (FacilitationTechnique.PRFAQ, "prfaq"),
            (FacilitationTechnique.PROBE, "probe"),
        ],
    )
    def test_each_member_is_read_from_its_own_field(self, member: FacilitationTechnique, field: str) -> None:
        briefs = PanelTechniqueBriefs.model_validate(some_technique_briefs())

        assert briefs.brief_for_technique(member) == getattr(briefs, field)

    @pytest.mark.parametrize("member", list(FacilitationTechnique))
    def test_none_becomes_the_default(self, member: FacilitationTechnique) -> None:
        data = some_technique_briefs()
        data[member.value] = None

        with pytest.raises(SEPanelTechniqueBriefsInvalidBrief):
            PanelTechniqueBriefs.model_validate(data)

    @pytest.mark.parametrize("value", ["", "   ", 5, True, ["A brief."]])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        data = some_technique_briefs()
        data[FacilitationTechnique.ADVANCED_ELICITATION.value] = value

        with pytest.raises(SEPanelTechniqueBriefsInvalidBrief):
            PanelTechniqueBriefs.model_validate(data)

    @pytest.mark.parametrize("member", list(FacilitationTechnique))
    def test_a_missing_member_is_refused(self, member: FacilitationTechnique) -> None:
        data = some_technique_briefs()
        del data[member.value]

        with pytest.raises(ValidationError):
            PanelTechniqueBriefs.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = some_technique_briefs()
        data["wizard"] = "A brief."

        with pytest.raises(ValidationError):
            PanelTechniqueBriefs.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        briefs = PanelTechniqueBriefs.model_validate(some_technique_briefs())

        with pytest.raises(ValidationError):
            briefs.advanced_elicitation = "Another."

    def test_round_trip(self) -> None:
        data = some_technique_briefs()
        briefs = PanelTechniqueBriefs.model_validate(data)

        assert briefs.model_dump() == data
        assert PanelTechniqueBriefs.model_validate(briefs.model_dump()) == briefs
        assert PanelTechniqueBriefs.model_validate_json(briefs.model_dump_json()) == briefs

    def test_the_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEPanelTechniqueBriefsInvalidBrief, SEInvalidPanelTechniqueBriefsException)
        assert issubclass(SEInvalidPanelTechniqueBriefsException, SEInvalidModelException)
