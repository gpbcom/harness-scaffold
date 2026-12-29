from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.schedule.scenario.exception import (
    SEGraphScenarioInvalidLanes,
    SEGraphScenarioInvalidName,
    SEGraphScenarioInvalidReviewFactor,
    SEInvalidGraphScenarioException,
)
from hscaffold.model.module.ticket.schedule.scenario.scenario import GraphScenario


class TestGraphScenario:
    @staticmethod
    def _data() -> Dict[str, JsonValue]:
        return {"name": "k2", "lanes": 2, "review_factor": 1.0}

    def test_defaults(self) -> None:
        for name in ("name", "lanes", "review_factor"):
            assert GraphScenario.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        scenario = GraphScenario(name="  k4_light ", lanes=4, review_factor=0.5)

        assert scenario.name == "k4_light"
        assert scenario.lanes == 4
        assert scenario.review_factor == 0.5

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("name", SEGraphScenarioInvalidName),
            ("lanes", SEGraphScenarioInvalidLanes),
            ("review_factor", SEGraphScenarioInvalidReviewFactor),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = self._data()
        data[field] = None

        with pytest.raises(exception):
            GraphScenario.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SEGraphScenarioInvalidName),
            ("name", "  ", SEGraphScenarioInvalidName),
            ("name", 5, SEGraphScenarioInvalidName),
            ("lanes", 0, SEGraphScenarioInvalidLanes),
            ("lanes", -1, SEGraphScenarioInvalidLanes),
            ("lanes", 1.5, SEGraphScenarioInvalidLanes),
            ("lanes", "2", SEGraphScenarioInvalidLanes),
            ("lanes", True, SEGraphScenarioInvalidLanes),
            ("review_factor", 0, SEGraphScenarioInvalidReviewFactor),
            ("review_factor", 0.0, SEGraphScenarioInvalidReviewFactor),
            ("review_factor", -0.5, SEGraphScenarioInvalidReviewFactor),
            ("review_factor", "1.0", SEGraphScenarioInvalidReviewFactor),
            ("review_factor", True, SEGraphScenarioInvalidReviewFactor),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = self._data()
        data[field] = value

        with pytest.raises(exception):
            GraphScenario.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GraphScenario.model_validate({**self._data(), "colour": "red"})

    def test_round_trip(self) -> None:
        scenario = GraphScenario.model_validate(self._data())

        assert GraphScenario.model_validate(scenario.model_dump(by_alias=True)) == scenario
        assert GraphScenario.model_validate_json(scenario.model_dump_json()) == scenario

    def test_one_lane_and_a_whole_review_factor_are_accepted(self) -> None:
        scenario = GraphScenario.model_validate({"name": "serial", "lanes": 1, "review_factor": 1})

        assert scenario.lanes == 1
        assert scenario.review_factor == 1.0

    def test_the_model_is_frozen(self) -> None:
        scenario = GraphScenario.model_validate(self._data())

        with pytest.raises(ValidationError):
            scenario.lanes = 3

    @pytest.mark.parametrize(
        "exception",
        [SEGraphScenarioInvalidLanes, SEGraphScenarioInvalidName, SEGraphScenarioInvalidReviewFactor],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidGraphScenarioException)
        assert issubclass(SEInvalidGraphScenarioException, SEInvalidModelException)
