from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.schedule.entry.hour.exception import (
    SEHourEntryInvalidHoursH,
    SEHourEntryInvalidKey,
    SEInvalidHourEntryException,
)
from hscaffold.model.module.ticket.schedule.entry.hour.hour import HourEntry


class TestHourEntry:
    @staticmethod
    def _data() -> Dict[str, JsonValue]:
        return {"key": "S", "hours_h": 0.28}

    def test_defaults(self) -> None:
        for name in ("key", "hours_h"):
            assert HourEntry.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        entry = HourEntry(key=" T0.01 ", hours_h=2)

        assert entry.key == " T0.01 "
        assert isinstance(entry.hours_h, float)
        assert entry.hours_h == 2.0

    @pytest.mark.parametrize(
        ("field", "exception"), [("key", SEHourEntryInvalidKey), ("hours_h", SEHourEntryInvalidHoursH)]
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            HourEntry.model_validate({**self._data(), field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("key", "", SEHourEntryInvalidKey),
            ("key", 5, SEHourEntryInvalidKey),
            ("hours_h", -0.1, SEHourEntryInvalidHoursH),
            ("hours_h", True, SEHourEntryInvalidHoursH),
            ("hours_h", "1", SEHourEntryInvalidHoursH),
            ("hours_h", float("inf"), SEHourEntryInvalidHoursH),
            ("hours_h", float("nan"), SEHourEntryInvalidHoursH),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            HourEntry.model_validate({**self._data(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            HourEntry.model_validate({**self._data(), "colour": "red"})

    def test_round_trip(self) -> None:
        entry = HourEntry.model_validate(self._data())

        assert entry.model_dump() == {"key": "S", "hours_h": 0.28}
        assert HourEntry.model_validate(entry.model_dump()) == entry
        assert HourEntry.model_validate_json(entry.model_dump_json()) == entry

    def test_the_model_is_frozen(self) -> None:
        entry = HourEntry.model_validate(self._data())

        with pytest.raises(ValidationError):
            entry.hours_h = 1.0

    @pytest.mark.parametrize("exception", [SEHourEntryInvalidHoursH, SEHourEntryInvalidKey])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidHourEntryException)
        assert issubclass(SEInvalidHourEntryException, SEInvalidModelException)
