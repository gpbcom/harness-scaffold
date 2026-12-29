from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.schedule.wait.exception import (
    SEFieldWaitEndBeforeStart,
    SEFieldWaitInvalidAfter,
    SEFieldWaitInvalidEnd,
    SEFieldWaitInvalidStart,
    SEInvalidFieldWaitException,
)
from hscaffold.model.module.ticket.schedule.wait.wait import FieldWait


class TestFieldWait:
    @staticmethod
    def _data() -> Dict[str, JsonValue]:
        return {"after": "A pilot customer signs.", "start": "2027-01-04", "end": "2027-01-18"}

    def test_defaults(self) -> None:
        for name in ("after", "start", "end"):
            assert FieldWait.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        wait = FieldWait(after="  A pilot signs.  ", start=" 2027-01-04 ", end=" 2027-01-18 ")

        assert wait.after == "A pilot signs."
        assert wait.start == "2027-01-04"
        assert wait.end == "2027-01-18"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("after", SEFieldWaitInvalidAfter), ("start", SEFieldWaitInvalidStart), ("end", SEFieldWaitInvalidEnd)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = self._data()
        data[field] = None

        with pytest.raises(exception):
            FieldWait.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("after", "", SEFieldWaitInvalidAfter),
            ("after", "  ", SEFieldWaitInvalidAfter),
            ("after", 5, SEFieldWaitInvalidAfter),
            ("start", "", SEFieldWaitInvalidStart),
            ("start", "tomorrow", SEFieldWaitInvalidStart),
            ("start", "2027-13-01", SEFieldWaitInvalidStart),
            ("start", "04/01/2027", SEFieldWaitInvalidStart),
            ("start", 20270104, SEFieldWaitInvalidStart),
            ("end", "", SEFieldWaitInvalidEnd),
            ("end", "2027-02-30", SEFieldWaitInvalidEnd),
            ("end", 5, SEFieldWaitInvalidEnd),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = self._data()
        data[field] = value

        with pytest.raises(exception):
            FieldWait.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            FieldWait.model_validate({**self._data(), "colour": "red"})

    def test_round_trip(self) -> None:
        wait = FieldWait.model_validate(self._data())

        assert FieldWait.model_validate(wait.model_dump(by_alias=True)) == wait
        assert FieldWait.model_validate_json(wait.model_dump_json()) == wait

    def test_an_end_before_the_start_is_refused(self) -> None:
        with pytest.raises(SEFieldWaitEndBeforeStart):
            FieldWait.model_validate({**self._data(), "start": "2027-01-18", "end": "2027-01-17"})

    def test_an_end_on_the_day_of_the_start_is_accepted(self) -> None:
        wait = FieldWait.model_validate({**self._data(), "end": "2027-01-04"})

        assert wait.end == wait.start

    def test_the_model_is_frozen(self) -> None:
        wait = FieldWait.model_validate(self._data())

        with pytest.raises(ValidationError):
            wait.after = "Other."

    @pytest.mark.parametrize(
        "exception",
        [SEFieldWaitEndBeforeStart, SEFieldWaitInvalidAfter, SEFieldWaitInvalidEnd, SEFieldWaitInvalidStart],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidFieldWaitException)
        assert issubclass(SEInvalidFieldWaitException, SEInvalidModelException)
