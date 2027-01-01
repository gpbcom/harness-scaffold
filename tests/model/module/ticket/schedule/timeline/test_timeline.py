from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.schedule.entry.hour.hour import HourEntry
from hscaffold.model.module.ticket.schedule.timeline.exception import (
    SEInvalidScenarioScheduleException,
    SEScenarioScheduleInvalidEndsH,
    SEScenarioScheduleInvalidLanes,
    SEScenarioScheduleInvalidName,
    SEScenarioScheduleInvalidReviewFactor,
    SEScenarioScheduleInvalidStartsH,
    SEScenarioScheduleTicketsDiffer,
)
from hscaffold.model.module.ticket.schedule.timeline.timeline import ScenarioSchedule


def valid_data() -> Dict[str, JsonValue]:
    return {
        "name": "k4",
        "lanes": 4,
        "review_factor": 1.5,
        "starts_h": {"T1.01": 0.0, "T1.02": 0.5},
        "ends_h": {"T1.01": 0.5, "T1.02": 1.25},
    }


class TestScenarioSchedule:
    def test_defaults(self) -> None:
        schedule = ScenarioSchedule(name="k4", lanes=4, review_factor=1.0)

        assert schedule.starts_h == []
        assert schedule.ends_h == []
        for name in ("name", "lanes", "review_factor"):
            assert ScenarioSchedule.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        schedule = ScenarioSchedule.model_validate({**valid_data(), "name": " k4 "})

        assert schedule.name == "k4"
        assert schedule.lanes == 4
        assert schedule.review_factor == 1.5
        assert schedule.starts_h == [HourEntry(key="T1.01", hours_h=0.0), HourEntry(key="T1.02", hours_h=0.5)]
        assert schedule.ends_h == [HourEntry(key="T1.01", hours_h=0.5), HourEntry(key="T1.02", hours_h=1.25)]

    @pytest.mark.parametrize("field", ["starts_h", "ends_h"])
    def test_none_becomes_the_default(self, field: str) -> None:
        data = {**valid_data(), "starts_h": {}, "ends_h": {}, field: None}

        assert getattr(ScenarioSchedule.model_validate(data), field) == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SEScenarioScheduleInvalidName),
            ("name", "  ", SEScenarioScheduleInvalidName),
            ("name", 4, SEScenarioScheduleInvalidName),
            ("name", None, SEScenarioScheduleInvalidName),
            ("lanes", 0, SEScenarioScheduleInvalidLanes),
            ("lanes", -1, SEScenarioScheduleInvalidLanes),
            ("lanes", 1.5, SEScenarioScheduleInvalidLanes),
            ("lanes", "4", SEScenarioScheduleInvalidLanes),
            ("lanes", True, SEScenarioScheduleInvalidLanes),
            ("lanes", None, SEScenarioScheduleInvalidLanes),
            ("review_factor", 0, SEScenarioScheduleInvalidReviewFactor),
            ("review_factor", -0.5, SEScenarioScheduleInvalidReviewFactor),
            ("review_factor", "1.0", SEScenarioScheduleInvalidReviewFactor),
            ("review_factor", True, SEScenarioScheduleInvalidReviewFactor),
            ("review_factor", None, SEScenarioScheduleInvalidReviewFactor),
            ("starts_h", [0.0], SEScenarioScheduleInvalidStartsH),
            ("starts_h", {"T1.1": 0.0}, SEScenarioScheduleInvalidStartsH),
            ("starts_h", {"T1.01": -1.0}, SEScenarioScheduleInvalidStartsH),
            ("starts_h", {"T1.01": "0"}, SEScenarioScheduleInvalidStartsH),
            ("starts_h", {"T1.01": True}, SEScenarioScheduleInvalidStartsH),
            ("ends_h", "1.0", SEScenarioScheduleInvalidEndsH),
            ("ends_h", {"K01": 1.0}, SEScenarioScheduleInvalidEndsH),
            ("ends_h", {"T1.01": -1.0}, SEScenarioScheduleInvalidEndsH),
            ("ends_h", {"T1.01": None}, SEScenarioScheduleInvalidEndsH),
            ("ends_h", {"T1.01": False}, SEScenarioScheduleInvalidEndsH),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            ScenarioSchedule.model_validate(data)

    @pytest.mark.parametrize(
        ("starts_h", "ends_h"),
        [
            ({"T1.01": 0.0}, {"T1.02": 1.0}),
            ({"T1.01": 0.0, "T1.02": 0.0}, {"T1.01": 1.0}),
            ({"T1.01": 0.0}, {"T1.01": 1.0, "T1.02": 1.0}),
            ({"T1.01": 2.0}, {"T1.01": 1.0}),
        ],
    )
    def test_starts_and_ends_that_do_not_match_are_refused(
        self, starts_h: Dict[str, float], ends_h: Dict[str, float]
    ) -> None:
        with pytest.raises(SEScenarioScheduleTicketsDiffer):
            ScenarioSchedule(
                name="k4",
                lanes=4,
                review_factor=1.0,
                starts_h=[HourEntry(key=key, hours_h=hour) for key, hour in starts_h.items()],
                ends_h=[HourEntry(key=key, hours_h=hour) for key, hour in ends_h.items()],
            )

    def test_a_ticket_may_end_at_the_hour_it_starts(self) -> None:
        schedule = ScenarioSchedule.model_validate(
            {**valid_data(), "starts_h": {"T1.01": 2.0}, "ends_h": {"T1.01": 2.0}}
        )

        assert schedule.ends_h == [HourEntry(key="T1.01", hours_h=2.0)]

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ScenarioSchedule.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        schedule = ScenarioSchedule.model_validate(valid_data())

        assert ScenarioSchedule.model_validate(schedule.model_dump()) == schedule
        assert ScenarioSchedule.model_validate_json(schedule.model_dump_json()) == schedule

    def test_the_model_is_frozen(self) -> None:
        schedule = ScenarioSchedule.model_validate(valid_data())

        with pytest.raises(ValidationError):
            schedule.lanes = 2

    @pytest.mark.parametrize(
        "exception",
        [
            SEScenarioScheduleInvalidEndsH,
            SEScenarioScheduleInvalidLanes,
            SEScenarioScheduleInvalidName,
            SEScenarioScheduleInvalidReviewFactor,
            SEScenarioScheduleInvalidStartsH,
            SEScenarioScheduleTicketsDiffer,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidScenarioScheduleException)
        assert issubclass(SEInvalidScenarioScheduleException, SEInvalidModelException)

    def test_the_mapping_and_the_list_of_entries_give_equal_models(self) -> None:
        mapping = ScenarioSchedule.model_validate(valid_data())

        models = ScenarioSchedule.model_validate(
            {
                **valid_data(),
                "starts_h": [HourEntry(key="T1.01", hours_h=0.0), HourEntry(key="T1.02", hours_h=0.5)],
                "ends_h": [{"key": "T1.01", "hours_h": 0.5}, {"key": "T1.02", "hours_h": 1.25}],
            }
        )

        assert models == mapping

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            (
                "starts_h",
                [HourEntry(key="T1.01", hours_h=0), HourEntry(key="T1.01", hours_h=0)],
                SEScenarioScheduleInvalidStartsH,
            ),
            (
                "ends_h",
                [HourEntry(key="T1.01", hours_h=1), HourEntry(key="T1.01", hours_h=1)],
                SEScenarioScheduleInvalidEndsH,
            ),
            ("starts_h", [HourEntry(key="K01", hours_h=0)], SEScenarioScheduleInvalidStartsH),
            ("ends_h", [HourEntry(key="K01", hours_h=1)], SEScenarioScheduleInvalidEndsH),
        ],
        ids=["starts-twice", "ends-twice", "starts-malformed", "ends-malformed"],
    )
    def test_a_list_with_a_repeated_or_malformed_ticket_id_is_refused(
        self, field: str, value: JsonValue, exception: Type[Exception]
    ) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            ScenarioSchedule.model_validate(data)

    def test_the_dumps_write_the_mappings_of_before(self) -> None:
        schedule = ScenarioSchedule.model_validate(
            {**valid_data(), "starts_h": {"T1.02": 0.5, "T1.01": 0}, "ends_h": {"T1.02": 1.25, "T1.01": 0.5}}
        )
        expected = {"starts_h": {"T1.02": 0.5, "T1.01": 0.0}, "ends_h": {"T1.02": 1.25, "T1.01": 0.5}}
        fields = {"starts_h", "ends_h"}

        assert schedule.model_dump(include=fields) == expected
        assert schedule.model_dump(mode="json", by_alias=True, include=fields) == expected
        assert schedule.model_dump_json(by_alias=True, include=fields) == (
            '{"starts_h":{"T1.02":0.5,"T1.01":0.0},"ends_h":{"T1.02":1.25,"T1.01":0.5}}'
        )
