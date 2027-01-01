from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.schedule.calibration.calibration import Calibration
from hscaffold.model.module.ticket.schedule.entry.hour.hour import HourEntry
from hscaffold.model.module.ticket.schedule.hour.exception import (
    SEGraphHoursInvalidAgent,
    SEGraphHoursInvalidCalibration,
    SEGraphHoursInvalidHuman,
    SEGraphHoursInvalidPerDayH,
    SEGraphHoursSizesDiffer,
    SEInvalidGraphHoursException,
)
from hscaffold.model.module.ticket.schedule.hour.hour import GraphHours


class TestGraphHours:
    @staticmethod
    def _data() -> Dict[str, JsonValue]:
        return {"agent": {"S": 0.28, "M": 0.57}, "human": {"S": 0.3, "M": 0.5}, "per_day": 6.0}

    @staticmethod
    def _calibration() -> Dict[str, JsonValue]:
        return {
            "phase": "P0",
            "tickets": 25,
            "measured_h": 15.86,
            "estimated_h": 22.4,
            "ratio": 0.71,
            "sizes": {"M": {"tickets": 19, "estimate_h": 0.8, "median_h": 0.57, "rule": "median"}},
        }

    def test_defaults(self) -> None:
        hours = GraphHours.model_validate(self._data())

        assert hours.calibration is None
        for name in ("agent", "human", "per_day_h"):
            assert GraphHours.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        hours = GraphHours.model_validate(
            {"agent": {" S ": 0, "M": 1}, "human": {"S": 0.5, "M": 2}, "per_day": 6, "calibration": self._calibration()}
        )

        assert hours.agent == [HourEntry(key="S", hours_h=0.0), HourEntry(key="M", hours_h=1.0)]
        assert hours.human == [HourEntry(key="S", hours_h=0.5), HourEntry(key="M", hours_h=2.0)]
        assert hours.per_day_h == 6.0
        assert hours.calibration == Calibration.model_validate(self._calibration())

    def test_none_becomes_the_default(self) -> None:
        hours = GraphHours.model_validate({**self._data(), "calibration": None})

        assert hours.calibration is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("agent", None, SEGraphHoursInvalidAgent),
            ("agent", {}, SEGraphHoursInvalidAgent),
            ("agent", 5, SEGraphHoursInvalidAgent),
            ("agent", [], SEGraphHoursInvalidAgent),
            ("agent", {"": 1.0}, SEGraphHoursInvalidAgent),
            ("agent", {"  ": 1.0}, SEGraphHoursInvalidAgent),
            ("agent", {"S": -0.1}, SEGraphHoursInvalidAgent),
            ("agent", {"S": True}, SEGraphHoursInvalidAgent),
            ("agent", {"S": "1"}, SEGraphHoursInvalidAgent),
            ("human", None, SEGraphHoursInvalidHuman),
            ("human", {}, SEGraphHoursInvalidHuman),
            ("human", {"S": -1}, SEGraphHoursInvalidHuman),
            ("human", {"S": False}, SEGraphHoursInvalidHuman),
            ("per_day", None, SEGraphHoursInvalidPerDayH),
            ("per_day", 0, SEGraphHoursInvalidPerDayH),
            ("per_day", -6.0, SEGraphHoursInvalidPerDayH),
            ("per_day", True, SEGraphHoursInvalidPerDayH),
            ("per_day", "6", SEGraphHoursInvalidPerDayH),
            ("calibration", 5, SEGraphHoursInvalidCalibration),
            ("calibration", "P0", SEGraphHoursInvalidCalibration),
            ("calibration", [], SEGraphHoursInvalidCalibration),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = self._data()
        data[field] = value

        with pytest.raises(exception):
            GraphHours.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GraphHours.model_validate({**self._data(), "colour": "red"})

    def test_round_trip(self) -> None:
        hours = GraphHours.model_validate({**self._data(), "calibration": self._calibration()})

        assert GraphHours.model_validate(hours.model_dump(by_alias=True)) == hours
        assert GraphHours.model_validate_json(hours.model_dump_json(by_alias=True)) == hours

    def test_the_key_per_day_is_read_and_written(self) -> None:
        hours = GraphHours.model_validate(self._data())

        assert hours.per_day_h == 6.0
        assert hours.model_dump(by_alias=True)["per_day"] == 6.0

    @pytest.mark.parametrize(
        "human",
        [{"S": 0.3}, {"S": 0.3, "M": 0.5, "L": 1.0}, {"S": 0.3, "L": 1.0}],
        ids=["one-missing", "one-more", "one-renamed"],
    )
    def test_agent_and_human_hours_naming_different_sizes_are_refused(self, human: Dict[str, JsonValue]) -> None:
        with pytest.raises(SEGraphHoursSizesDiffer):
            GraphHours.model_validate({**self._data(), "human": human})

    def test_the_model_is_frozen(self) -> None:
        hours = GraphHours.model_validate(self._data())

        with pytest.raises(ValidationError):
            hours.per_day_h = 8.0

    @pytest.mark.parametrize(
        "exception",
        [
            SEGraphHoursInvalidAgent,
            SEGraphHoursInvalidCalibration,
            SEGraphHoursInvalidHuman,
            SEGraphHoursInvalidPerDayH,
            SEGraphHoursSizesDiffer,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidGraphHoursException)
        assert issubclass(SEInvalidGraphHoursException, SEInvalidModelException)

    def test_the_mapping_and_the_list_of_entries_give_equal_models(self) -> None:
        mapping = GraphHours.model_validate(self._data())

        models = GraphHours.model_validate(
            {
                **self._data(),
                "agent": [HourEntry(key="S", hours_h=0.28), HourEntry(key="M", hours_h=0.57)],
                "human": [{"key": "S", "hours_h": 0.3}, {"key": "M", "hours_h": 0.5}],
            }
        )

        assert models == mapping

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("agent", {"S": 1.0, " S ": 2.0}, SEGraphHoursInvalidAgent),
            ("agent", [HourEntry(key="S", hours_h=1), HourEntry(key="S", hours_h=2)], SEGraphHoursInvalidAgent),
            ("human", {"S": 1.0, " S ": 2.0}, SEGraphHoursInvalidHuman),
            ("human", [HourEntry(key="S", hours_h=1), HourEntry(key="S", hours_h=2)], SEGraphHoursInvalidHuman),
        ],
        ids=["agent-mapping", "agent-list", "human-mapping", "human-list"],
    )
    def test_a_size_given_twice_is_refused(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = self._data()
        data[field] = value

        with pytest.raises(exception):
            GraphHours.model_validate(data)

    def test_the_dumps_write_the_mappings_of_before(self) -> None:
        hours = GraphHours.model_validate(self._data())
        expected = {"agent": {"S": 0.28, "M": 0.57}, "human": {"S": 0.3, "M": 0.5}}

        assert hours.model_dump(include={"agent", "human"}) == expected
        assert hours.model_dump(mode="json", by_alias=True, include={"agent", "human"}) == expected
        assert hours.model_dump_json(by_alias=True, include={"agent", "human"}) == (
            '{"agent":{"S":0.28,"M":0.57},"human":{"S":0.3,"M":0.5}}'
        )
