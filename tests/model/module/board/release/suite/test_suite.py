from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.release.suite.exception import (
    SEInvalidSuiteResultException,
    SESuiteResultInvalidCount,
    SESuiteResultInvalidName,
    SESuiteResultInvalidTime,
)
from hscaffold.model.module.board.release.suite.suite import SuiteResult


def a_data() -> Dict[str, JsonValue]:
    return {"name": "unit"}


class TestSuiteResult:
    def test_defaults(self) -> None:
        suite = SuiteResult(name="unit")

        assert suite.name == "unit"
        assert suite.passed == 0
        assert suite.failed == 0
        assert suite.skipped == 0
        assert suite.time_s == 0.0

    def test_full_valid_construction(self) -> None:
        suite = SuiteResult(name="  unit  ", passed=10, failed=2, skipped=3, time_s=1.5)

        assert suite.name == "unit"
        assert suite.passed == 10
        assert suite.failed == 2
        assert suite.skipped == 3
        assert suite.time_s == 1.5

    def test_the_time_is_read_from_its_alias(self) -> None:
        suite = SuiteResult.model_validate({"name": "unit", "time-s": 2.5})

        assert suite.time_s == 2.5

    def test_none_becomes_the_default(self) -> None:
        suite = SuiteResult.model_validate(
            {**a_data(), "passed": None, "failed": None, "skipped": None, "time_s": None}
        )

        assert suite.passed == 0
        assert suite.failed == 0
        assert suite.skipped == 0
        assert suite.time_s == 0.0

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", None, SESuiteResultInvalidName),
            ("name", "", SESuiteResultInvalidName),
            ("name", "   ", SESuiteResultInvalidName),
            ("name", 5, SESuiteResultInvalidName),
            ("name", True, SESuiteResultInvalidName),
            ("passed", True, SESuiteResultInvalidCount),
            ("passed", -1, SESuiteResultInvalidCount),
            ("passed", "x", SESuiteResultInvalidCount),
            ("failed", True, SESuiteResultInvalidCount),
            ("failed", -1, SESuiteResultInvalidCount),
            ("failed", "x", SESuiteResultInvalidCount),
            ("skipped", True, SESuiteResultInvalidCount),
            ("skipped", -1, SESuiteResultInvalidCount),
            ("skipped", "x", SESuiteResultInvalidCount),
            ("time_s", True, SESuiteResultInvalidTime),
            ("time_s", -0.5, SESuiteResultInvalidTime),
            ("time_s", "x", SESuiteResultInvalidTime),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_data()
        data[field] = value

        with pytest.raises(exception):
            SuiteResult.model_validate(data)

    def test_a_missing_name_is_refused(self) -> None:
        with pytest.raises(SESuiteResultInvalidName):
            SuiteResult.model_validate({})

    @pytest.mark.parametrize(
        "exception",
        [SESuiteResultInvalidCount, SESuiteResultInvalidName, SESuiteResultInvalidTime],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidSuiteResultException)
        assert issubclass(SEInvalidSuiteResultException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            SuiteResult.model_validate({**a_data(), "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        suite = SuiteResult.model_validate(a_data())

        with pytest.raises(ValidationError):
            suite.passed = 3

    def test_round_trip(self) -> None:
        suite = SuiteResult(name="unit", passed=4, failed=1, skipped=2, time_s=3.25)

        dumped = suite.model_dump(by_alias=True)

        assert dumped["time-s"] == 3.25
        assert SuiteResult.model_validate(dumped) == suite
        assert SuiteResult.model_validate_json(suite.model_dump_json(by_alias=True)) == suite
