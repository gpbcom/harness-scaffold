from __future__ import annotations

# Standard library imports
from typing import List, Tuple, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.capture import exception as exception_package
from hscaffold.module.adoption.capture.exception.adoption_capture_errors import (
    SEAdoptionCaptureError,
    SEAdoptionCaptureRealAccountError,
    SEAdoptionCaptureSourceError,
)
from hscaffold.module.adoption.exception import SEAdoptionError

BASES: List[Tuple[Type[SEAdoptionCaptureError], Type[SEAdoptionError]]] = [
    (SEAdoptionCaptureError, SEAdoptionError),
    (SEAdoptionCaptureRealAccountError, SEAdoptionCaptureError),
    (SEAdoptionCaptureSourceError, SEAdoptionCaptureError),
]

EXIT_CODES: List[Tuple[Type[SEAdoptionCaptureError], ExitCode]] = [
    (SEAdoptionCaptureError, ExitCode.FAILURE),
    (SEAdoptionCaptureRealAccountError, ExitCode.USAGE),
    (SEAdoptionCaptureSourceError, ExitCode.FAILURE),
]

ALL_ERRORS: List[Type[SEAdoptionCaptureError]] = [error_class for error_class, _ in EXIT_CODES]


class TestAdoptionCaptureErrors:
    @pytest.mark.parametrize(("error_class", "base"), BASES)
    def test_each_error_subclasses_its_base(
        self, error_class: Type[SEAdoptionCaptureError], base: Type[SEAdoptionError]
    ) -> None:
        assert error_class.__bases__ == (base,)

    @pytest.mark.parametrize(("error_class", "exit_code"), EXIT_CODES)
    def test_each_error_has_its_exit_code(self, error_class: Type[SEAdoptionCaptureError], exit_code: ExitCode) -> None:
        assert exit_code == error_class.EXIT_CODE
        assert error_class("cause", "action").exit_code == exit_code

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_an_error_keeps_its_cause_and_action(self, error_class: Type[SEAdoptionCaptureError]) -> None:
        error = error_class("The capture could not start.", "Check the configuration.")
        assert error.cause == "The capture could not start."
        assert error.action == "Check the configuration."
        assert error.message == "The capture could not start.\nCheck the configuration."

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_the_package_re_exports_each_error(self, error_class: Type[SEAdoptionCaptureError]) -> None:
        assert getattr(exception_package, error_class.__name__) is error_class

    def test_the_package_lists_the_three_errors_in_a_sorted_all(self) -> None:
        assert exception_package.__all__ == sorted(error_class.__name__ for error_class in ALL_ERRORS)
