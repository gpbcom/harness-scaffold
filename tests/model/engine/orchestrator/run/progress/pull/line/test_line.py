from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.progress.pull.line.exception import (
    SEInvalidPullRequestLineException,
    SEPullRequestLineInvalidBase,
    SEPullRequestLineInvalidConflicts,
    SEPullRequestLineInvalidCount,
    SEPullRequestLineInvalidNumber,
    SEPullRequestLineInvalidTicketId,
)
from hscaffold.model.engine.orchestrator.run.progress.pull.line.line import PullRequestLine


def valid_data() -> Dict[str, JsonValue]:
    return {"ticket_id": "T9.54", "number": 652, "base": "develop"}


class TestPullRequestLine:
    def test_defaults(self) -> None:
        line = PullRequestLine.model_validate(valid_data())

        assert line.passed == 0
        assert line.failed == 0
        assert line.pending == 0
        assert line.conflicts is False

    def test_full_valid_construction(self) -> None:
        line = PullRequestLine.model_validate(
            {
                "ticket_id": " T9.54 ",
                "number": PullRequestLine.NUMBER_MIN,
                "base": " develop ",
                "passed": 7,
                "failed": 2,
                "pending": 3,
                "conflicts": True,
            }
        )

        assert line.ticket_id == "T9.54"
        assert line.number == 1
        assert line.base == "develop"
        assert line.passed == 7
        assert line.failed == 2
        assert line.pending == 3
        assert line.conflicts is True

    def test_none_becomes_the_default(self) -> None:
        data = valid_data()
        data["passed"] = None
        data["failed"] = None
        data["pending"] = None
        data["conflicts"] = None

        line = PullRequestLine.model_validate(data)

        assert line.passed == 0
        assert line.failed == 0
        assert line.pending == 0
        assert line.conflicts is False

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("ticket_id", "", SEPullRequestLineInvalidTicketId),
            ("ticket_id", "   ", SEPullRequestLineInvalidTicketId),
            ("ticket_id", 5, SEPullRequestLineInvalidTicketId),
            ("ticket_id", None, SEPullRequestLineInvalidTicketId),
            ("number", 0, SEPullRequestLineInvalidNumber),
            ("number", -1, SEPullRequestLineInvalidNumber),
            ("number", True, SEPullRequestLineInvalidNumber),
            ("number", 1.5, SEPullRequestLineInvalidNumber),
            ("number", "652", SEPullRequestLineInvalidNumber),
            ("number", None, SEPullRequestLineInvalidNumber),
            ("base", "", SEPullRequestLineInvalidBase),
            ("base", "   ", SEPullRequestLineInvalidBase),
            ("base", 5, SEPullRequestLineInvalidBase),
            ("base", None, SEPullRequestLineInvalidBase),
            ("passed", True, SEPullRequestLineInvalidCount),
            ("passed", -1, SEPullRequestLineInvalidCount),
            ("passed", 1.5, SEPullRequestLineInvalidCount),
            ("failed", False, SEPullRequestLineInvalidCount),
            ("failed", -1, SEPullRequestLineInvalidCount),
            ("failed", "2", SEPullRequestLineInvalidCount),
            ("pending", True, SEPullRequestLineInvalidCount),
            ("pending", -1, SEPullRequestLineInvalidCount),
            ("pending", "3", SEPullRequestLineInvalidCount),
            ("conflicts", 0, SEPullRequestLineInvalidConflicts),
            ("conflicts", 1, SEPullRequestLineInvalidConflicts),
            ("conflicts", "yes", SEPullRequestLineInvalidConflicts),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            PullRequestLine.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEPullRequestLineInvalidBase,
            SEPullRequestLineInvalidConflicts,
            SEPullRequestLineInvalidCount,
            SEPullRequestLineInvalidNumber,
            SEPullRequestLineInvalidTicketId,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPullRequestLineException)
        assert issubclass(SEInvalidPullRequestLineException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            PullRequestLine.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        line = PullRequestLine.model_validate(valid_data())

        with pytest.raises(ValidationError):
            line.base = "master"

    def test_round_trip(self) -> None:
        data = valid_data()
        data["passed"] = 4
        data["conflicts"] = True
        line = PullRequestLine.model_validate(data)

        assert PullRequestLine.model_validate(line.model_dump(mode="json")) == line
