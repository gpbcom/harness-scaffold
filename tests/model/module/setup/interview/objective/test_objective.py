from __future__ import annotations

# Standard library imports
from typing import Dict, Optional, Tuple, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.objective.enums import ObjectiveBand
from hscaffold.model.module.setup.interview.objective.exception import (
    SEInterviewObjectiveInvalidBand,
    SEInterviewObjectiveInvalidName,
    SEInterviewObjectiveInvalidScaled,
    SEInterviewObjectiveNoValue,
    SEInvalidInterviewObjectiveException,
)
from hscaffold.model.module.setup.interview.objective.objective import InterviewObjective


def a_banded() -> Dict[str, JsonValue]:
    return {
        "name": "Test coverage",
        "passable": "60 percent",
        "good": "80 percent",
        "excellent": "95 percent",
    }


class TestInterviewObjective:
    def test_defaults(self) -> None:
        objective = InterviewObjective.model_validate({"name": "Test coverage", "good": "80 percent"})

        assert objective.name == "Test coverage"
        assert objective.passable is None
        assert objective.good == "80 percent"
        assert objective.excellent is None
        assert objective.scaled is True

    def test_full_valid_construction(self) -> None:
        objective = InterviewObjective.model_validate(
            {
                "name": " Test coverage ",
                "passable": " 60 percent ",
                "good": " 80 percent \n",
                "excellent": " 95 percent ",
                "scaled": False,
            }
        )

        assert objective.name == "Test coverage"
        assert objective.passable == "60 percent"
        assert objective.good == "80 percent"
        assert objective.excellent == "95 percent"
        assert objective.scaled is False

    @pytest.mark.parametrize("field", ["passable", "good", "excellent", "scaled"])
    def test_none_becomes_the_default(self, field: str) -> None:
        data = a_banded()
        data[field] = None

        objective = InterviewObjective.model_validate(data)

        expected: Optional[bool] = True if field == "scaled" else None
        assert getattr(objective, field) == expected

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SEInterviewObjectiveInvalidName),
            ("name", "   ", SEInterviewObjectiveInvalidName),
            ("name", 5, SEInterviewObjectiveInvalidName),
            ("name", True, SEInterviewObjectiveInvalidName),
            ("name", None, SEInterviewObjectiveInvalidName),
            ("passable", "", SEInterviewObjectiveInvalidBand),
            ("passable", "  ", SEInterviewObjectiveInvalidBand),
            ("passable", 5, SEInterviewObjectiveInvalidBand),
            ("good", "", SEInterviewObjectiveInvalidBand),
            ("good", True, SEInterviewObjectiveInvalidBand),
            ("excellent", "", SEInterviewObjectiveInvalidBand),
            ("excellent", ["95"], SEInterviewObjectiveInvalidBand),
            ("scaled", "yes", SEInterviewObjectiveInvalidScaled),
            ("scaled", 1, SEInterviewObjectiveInvalidScaled),
            ("scaled", 0, SEInterviewObjectiveInvalidScaled),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_banded()
        data[field] = value

        with pytest.raises(exception):
            InterviewObjective.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEInterviewObjectiveInvalidBand,
            SEInterviewObjectiveInvalidName,
            SEInterviewObjectiveInvalidScaled,
            SEInterviewObjectiveNoValue,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidInterviewObjectiveException)
        assert issubclass(SEInvalidInterviewObjectiveException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = a_banded()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            InterviewObjective.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        objective = InterviewObjective.model_validate(a_banded())

        with pytest.raises(ValidationError):
            objective.name = "Other"

    def test_round_trip(self) -> None:
        objective = InterviewObjective.model_validate({**a_banded(), "scaled": False})

        assert InterviewObjective.model_validate(objective.model_dump()) == objective
        assert InterviewObjective.model_validate_json(objective.model_dump_json()) == objective

    @pytest.mark.parametrize("band", ["passable", "good", "excellent"])
    def test_an_objective_with_one_value_is_valid(self, band: str) -> None:
        objective = InterviewObjective.model_validate({"name": "Release", band: "yes"})

        assert objective.value(ObjectiveBand(band)) == "yes"

    @pytest.mark.parametrize(
        "bands",
        [("passable", "good"), ("passable", "excellent"), ("good", "excellent")],
    )
    def test_an_objective_with_two_values_is_valid(self, bands: Tuple[str, str]) -> None:
        objective = InterviewObjective.model_validate({"name": "Release", bands[0]: "a", bands[1]: "b"})

        assert objective.value(ObjectiveBand(bands[0])) == "a"
        assert objective.value(ObjectiveBand(bands[1])) == "b"

    def test_an_objective_with_no_value_is_refused(self) -> None:
        with pytest.raises(SEInterviewObjectiveNoValue):
            InterviewObjective.model_validate({"name": "Release"})

    def test_an_objective_with_no_scale_and_no_value_is_refused(self) -> None:
        with pytest.raises(SEInterviewObjectiveNoValue):
            InterviewObjective.model_validate({"name": "Release", "scaled": False})

    @pytest.mark.parametrize("band", ["passable", "good", "excellent"])
    def test_an_empty_band_string_is_refused_and_not_turned_into_none(self, band: str) -> None:
        with pytest.raises(SEInterviewObjectiveInvalidBand):
            InterviewObjective.model_validate({**a_banded(), band: ""})

    @pytest.mark.parametrize("scaled", ["true", 1, 0, "no"])
    def test_a_non_bool_scaled_is_refused(self, scaled: JsonValue) -> None:
        with pytest.raises(SEInterviewObjectiveInvalidScaled):
            InterviewObjective.model_validate({**a_banded(), "scaled": scaled})

    @pytest.mark.parametrize(
        ("band", "expected"),
        [
            (ObjectiveBand.PASSABLE, "60 percent"),
            (ObjectiveBand.GOOD, "80 percent"),
            (ObjectiveBand.EXCELLENT, "95 percent"),
        ],
    )
    def test_value_gives_each_bands_value(self, band: ObjectiveBand, expected: str) -> None:
        assert InterviewObjective.model_validate(a_banded()).value(band) == expected

    def test_value_of_a_band_with_no_value_is_none(self) -> None:
        objective = InterviewObjective.model_validate({"name": "Release", "good": "yes"})

        assert objective.value(ObjectiveBand.PASSABLE) is None
        assert objective.value(ObjectiveBand.EXCELLENT) is None

    def test_the_kebab_case_aliases_are_what_is_written(self) -> None:
        objective = InterviewObjective.model_validate(a_banded())

        dumped = objective.model_dump(by_alias=True)

        assert dumped["name"] == "Test coverage"
        assert dumped["scaled"] is True
