from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.done.failure.exception import (
    SEDoneFailureInvalidFile,
    SEDoneFailureInvalidLine,
    SEDoneFailureInvalidMessage,
    SEDoneFailureLineWithoutFile,
    SEInvalidDoneFailureException,
)
from hscaffold.model.module.ticket.done.failure.failure import DoneFailure


def valid_data() -> Dict[str, JsonValue]:
    return {"message": "Line too long."}


class TestDoneFailure:
    def test_defaults(self) -> None:
        failure = DoneFailure.model_validate(valid_data())

        assert failure.file is None
        assert failure.line is None
        assert DoneFailure.model_fields["message"].is_required()
        assert DoneFailure.LINE_MIN == 1

    def test_full_valid_construction(self) -> None:
        failure = DoneFailure.model_validate({"file": "src/a.py", "line": 12, "message": " Bad. "})

        assert failure.file == "src/a.py"
        assert failure.line == 12
        assert failure.message == "Bad."

    def test_none_becomes_the_default(self) -> None:
        failure = DoneFailure.model_validate({"file": None, "line": None, "message": "Bad."})

        assert failure.file is None
        assert failure.line is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("file", "", SEDoneFailureInvalidFile),
            ("file", "/etc/passwd", SEDoneFailureInvalidFile),
            ("file", 5, SEDoneFailureInvalidFile),
            ("line", 0, SEDoneFailureInvalidLine),
            ("line", -3, SEDoneFailureInvalidLine),
            ("line", True, SEDoneFailureInvalidLine),
            ("line", "3", SEDoneFailureInvalidLine),
            ("message", "", SEDoneFailureInvalidMessage),
            ("message", "  ", SEDoneFailureInvalidMessage),
            ("message", None, SEDoneFailureInvalidMessage),
            ("message", 5, SEDoneFailureInvalidMessage),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data["file"] = "src/a.py"
        data[field] = value

        with pytest.raises(exception):
            DoneFailure.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            DoneFailure.model_validate(data)

    def test_round_trip(self) -> None:
        failure = DoneFailure.model_validate({"file": "src/a.py", "line": 3, "message": "Bad."})

        assert DoneFailure.model_validate(failure.model_dump(by_alias=True)) == failure
        assert DoneFailure.model_validate_json(failure.model_dump_json(by_alias=True)) == failure

    def test_a_line_without_a_file_is_refused(self) -> None:
        with pytest.raises(SEDoneFailureLineWithoutFile):
            DoneFailure.model_validate({"line": 4, "message": "Bad."})

    def test_a_file_without_a_line_is_accepted(self) -> None:
        assert DoneFailure.model_validate({"file": "a.py", "message": "Bad."}).line is None

    def test_the_first_line_is_accepted(self) -> None:
        assert DoneFailure.model_validate({"file": "a.py", "line": 1, "message": "Bad."}).line == 1

    @pytest.mark.parametrize(
        "exception",
        [
            SEDoneFailureInvalidFile,
            SEDoneFailureInvalidLine,
            SEDoneFailureInvalidMessage,
            SEDoneFailureLineWithoutFile,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidDoneFailureException)
        assert issubclass(SEInvalidDoneFailureException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        failure = DoneFailure.model_validate(valid_data())

        with pytest.raises(ValidationError):
            failure.message = "x"
