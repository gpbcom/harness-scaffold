from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.people import exception as people_exceptions
from hscaffold.core.config.people.exception import (
    SEPeopleAccountAutomation,
    SEPeopleAccountUnknown,
    SEPeopleError,
)
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode

ALL_ERRORS: List[Type[SEPeopleError]] = [SEPeopleError, SEPeopleAccountAutomation, SEPeopleAccountUnknown]


class TestPeopleErrors:
    def test_the_package_exports_exactly_its_errors_sorted(self) -> None:
        assert people_exceptions.__all__ == sorted(error_type.__name__ for error_type in ALL_ERRORS)

    def test_the_base_is_an_engine_error(self) -> None:
        assert issubclass(SEPeopleError, SEError)

    @pytest.mark.parametrize("error_type", [SEPeopleAccountAutomation, SEPeopleAccountUnknown])
    def test_each_error_is_caught_as_a_people_error(self, error_type: Type[SEPeopleError]) -> None:
        assert issubclass(error_type, SEPeopleError)

    @pytest.mark.parametrize("error_type", [SEPeopleAccountAutomation, SEPeopleAccountUnknown])
    def test_an_account_error_exits_with_usage(self, error_type: Type[SEPeopleError]) -> None:
        assert error_type.EXIT_CODE == ExitCode.USAGE

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_keeps_its_cause_and_action(self, error_type: Type[SEPeopleError]) -> None:
        error = error_type("h.yaml, line 3: nope.", "Fix it.")
        assert (error.cause, error.action) == ("h.yaml, line 3: nope.", "Fix it.")
