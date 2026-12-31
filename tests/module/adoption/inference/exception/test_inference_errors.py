from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.exception import SEAdoptionError
from hscaffold.module.adoption.inference import exception
from hscaffold.module.adoption.inference.exception import (
    SEInferenceAgentUnavailableError,
    SEInferenceAnswerUnreadableError,
    SEInferenceError,
    SEInferenceRunFailedError,
    SEInferenceTimeoutError,
)

ERRORS: List[Type[SEInferenceError]] = [
    SEInferenceError,
    SEInferenceAgentUnavailableError,
    SEInferenceAnswerUnreadableError,
    SEInferenceRunFailedError,
    SEInferenceTimeoutError,
]


class TestInferenceErrors:
    def test_the_base_error_subclasses_the_adoption_error(self) -> None:
        assert issubclass(SEInferenceError, SEAdoptionError)

    @pytest.mark.parametrize("error_class", ERRORS)
    def test_each_error_subclasses_the_inference_error(self, error_class: Type[SEInferenceError]) -> None:
        assert issubclass(error_class, SEInferenceError)

    @pytest.mark.parametrize("error_class", ERRORS)
    def test_an_error_keeps_its_cause_action_and_failure_code(self, error_class: Type[SEInferenceError]) -> None:
        error = error_class("The answer holds no data.", "Run the inference again.")
        assert error.cause == "The answer holds no data."
        assert error.action == "Run the inference again."
        assert error_class.EXIT_CODE == ExitCode.FAILURE
        assert error.exit_code == ExitCode.FAILURE

    def test_the_package_exports_the_five_errors_in_order(self) -> None:
        assert exception.__all__ == sorted(error_class.__name__ for error_class in ERRORS)

    def test_an_error_can_be_raised_and_caught_as_the_adoption_error(self) -> None:
        with pytest.raises(SEAdoptionError):
            raise SEInferenceRunFailedError("cause", "action")
