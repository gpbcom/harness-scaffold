from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.exception.adoption_errors import (
    SEAdoptionDuplicateStepError,
    SEAdoptionError,
    SEAdoptionNothingFoundError,
)

ALL_ERRORS: List[Type[SEAdoptionError]] = [
    SEAdoptionDuplicateStepError,
    SEAdoptionError,
    SEAdoptionNothingFoundError,
]


class TestAdoptionErrors:
    def test_the_base_error_subclasses_the_engine_error(self) -> None:
        assert issubclass(SEAdoptionError, SEError)

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_each_error_subclasses_the_adoption_error(self, error_class: Type[SEAdoptionError]) -> None:
        assert issubclass(error_class, SEAdoptionError)

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_each_error_exits_with_the_failure_code(self, error_class: Type[SEAdoptionError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE
        assert error_class("cause", "action").exit_code == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_an_error_keeps_its_cause_and_action_and_builds_its_message(
        self, error_class: Type[SEAdoptionError]
    ) -> None:
        error = error_class("Two steps share the scan stage.", "Remove one of them.")
        assert error.cause == "Two steps share the scan stage."
        assert error.action == "Remove one of them."
        assert error.message == "Two steps share the scan stage.\nRemove one of them."

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_an_error_can_be_raised_and_caught_as_the_base(self, error_class: Type[SEAdoptionError]) -> None:
        with pytest.raises(SEAdoptionError):
            raise error_class("cause", "action")
