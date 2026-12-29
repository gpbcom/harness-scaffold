from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.call import exception as call_exceptions
from hscaffold.core.call.exception import SECallError, SECallPolicyInvalid
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode

ALL_ERRORS: List[Type[SECallError]] = [SECallError, SECallPolicyInvalid]


class TestCallErrors:
    def test_the_package_exports_exactly_its_errors_sorted(self) -> None:
        assert call_exceptions.__all__ == sorted(error_type.__name__ for error_type in ALL_ERRORS)

    def test_the_base_is_an_engine_error(self) -> None:
        assert issubclass(SECallError, SEError)

    def test_an_invalid_policy_is_caught_as_a_call_error(self) -> None:
        assert issubclass(SECallPolicyInvalid, SECallError)

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_keeps_its_cause_and_its_action(self, error_type: Type[SECallError]) -> None:
        error = error_type("The section is missing.", "Add the section.")

        assert (error.cause, error.action) == ("The section is missing.", "Add the section.")

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_exits_with_failure(self, error_type: Type[SECallError]) -> None:
        assert error_type.EXIT_CODE == ExitCode.FAILURE
