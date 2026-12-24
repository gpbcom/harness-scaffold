from __future__ import annotations

# Standard library imports
from typing import List, Tuple, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.screen.exception import SEScreenError
from hscaffold.module.adoption.screen.spec import exception as exception_package
from hscaffold.module.adoption.screen.spec.exception.drawing_errors import (
    SEDrawingAgentFailedError,
    SEDrawingError,
    SEDrawingInputMissingError,
    SEDrawingRecordUnreadableError,
    SEDrawingWriteRefusedError,
)

EXIT_CODES: List[Tuple[Type[SEDrawingError], ExitCode]] = [
    (SEDrawingAgentFailedError, ExitCode.FAILURE),
    (SEDrawingError, ExitCode.FAILURE),
    (SEDrawingInputMissingError, ExitCode.USAGE),
    (SEDrawingRecordUnreadableError, ExitCode.FAILURE),
    (SEDrawingWriteRefusedError, ExitCode.FAILURE),
]

ALL_ERRORS: List[Type[SEDrawingError]] = [error_class for error_class, _ in EXIT_CODES]


class TestDrawingErrors:
    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_each_error_subclasses_the_drawing_and_the_screen_errors(self, error_class: Type[SEDrawingError]) -> None:
        assert issubclass(error_class, SEDrawingError)
        assert issubclass(error_class, SEScreenError)

    @pytest.mark.parametrize(("error_class", "exit_code"), EXIT_CODES)
    def test_each_error_has_its_exit_code(self, error_class: Type[SEDrawingError], exit_code: ExitCode) -> None:
        assert exit_code == error_class.EXIT_CODE
        assert error_class("cause", "action").exit_code == exit_code

    def test_a_missing_input_is_a_usage_failure(self) -> None:
        assert SEDrawingInputMissingError.EXIT_CODE == 2

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_an_error_keeps_its_cause_and_action(self, error_class: Type[SEDrawingError]) -> None:
        error = error_class("The inventory is missing.", "Run hscaffold adopt.")

        assert error.cause == "The inventory is missing."
        assert error.action == "Run hscaffold adopt."

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_the_package_re_exports_each_error(self, error_class: Type[SEDrawingError]) -> None:
        assert getattr(exception_package, error_class.__name__) is error_class

    def test_the_package_lists_the_five_errors_in_a_sorted_all(self) -> None:
        assert exception_package.__all__ == sorted(error_class.__name__ for error_class in ALL_ERRORS)
