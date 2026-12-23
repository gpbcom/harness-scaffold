from __future__ import annotations

# Standard library imports
from typing import List, Tuple, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.exception import SEAdoptionError
from hscaffold.module.adoption.screen import exception as exception_package
from hscaffold.module.adoption.screen.exception.screen_errors import (
    SEScreenAccountRefusedError,
    SEScreenConfigMissingError,
    SEScreenError,
    SEScreenInventoryUnwritableError,
    SEScreenStartError,
    SEScreenStartTimeoutError,
)

EXIT_CODES: List[Tuple[Type[SEScreenError], ExitCode]] = [
    (SEScreenAccountRefusedError, ExitCode.USAGE),
    (SEScreenConfigMissingError, ExitCode.USAGE),
    (SEScreenError, ExitCode.FAILURE),
    (SEScreenInventoryUnwritableError, ExitCode.FAILURE),
    (SEScreenStartError, ExitCode.FAILURE),
    (SEScreenStartTimeoutError, ExitCode.FAILURE),
]

ALL_ERRORS: List[Type[SEScreenError]] = [error_class for error_class, _ in EXIT_CODES]


class TestScreenErrors:
    def test_the_base_error_subclasses_the_adoption_error(self) -> None:
        assert issubclass(SEScreenError, SEAdoptionError)

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_each_error_subclasses_the_screen_error(self, error_class: Type[SEScreenError]) -> None:
        assert issubclass(error_class, SEScreenError)

    @pytest.mark.parametrize(("error_class", "exit_code"), EXIT_CODES)
    def test_each_error_has_its_exit_code(self, error_class: Type[SEScreenError], exit_code: ExitCode) -> None:
        assert exit_code == error_class.EXIT_CODE
        assert error_class("cause", "action").exit_code == exit_code

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_an_error_builds_its_message_from_its_cause_and_action(self, error_class: Type[SEScreenError]) -> None:
        error = error_class("The address did not answer.", "Start the application.")
        assert error.message == "The address did not answer.\nStart the application."

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_an_error_can_be_raised_and_caught_as_the_adoption_error(self, error_class: Type[SEScreenError]) -> None:
        with pytest.raises(SEAdoptionError):
            raise error_class("cause", "action")

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_the_package_re_exports_each_error(self, error_class: Type[SEScreenError]) -> None:
        assert getattr(exception_package, error_class.__name__) is error_class

    def test_the_package_lists_the_six_errors_in_a_sorted_all(self) -> None:
        assert exception_package.__all__ == sorted(error_class.__name__ for error_class in ALL_ERRORS)
