from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.exception import SEAdoptionError
from hscaffold.module.adoption.install import exception
from hscaffold.module.adoption.install.exception import (
    SEInstallAgentConfirmationError,
    SEInstallBackupError,
    SEInstallError,
    SEInstallReportError,
    SEInstallWriteError,
)

ALL_ERRORS: List[Type[SEInstallError]] = [
    SEInstallError,
    SEInstallAgentConfirmationError,
    SEInstallBackupError,
    SEInstallReportError,
    SEInstallWriteError,
]


class TestInstallErrors:
    def test_the_base_error_subclasses_the_adoption_error(self) -> None:
        assert issubclass(SEInstallError, SEAdoptionError)

    @pytest.mark.parametrize("error_class", ALL_ERRORS[1:])
    def test_each_error_subclasses_the_install_error(self, error_class: Type[SEInstallError]) -> None:
        assert issubclass(error_class, SEInstallError)

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_each_error_exits_with_the_failure_code(self, error_class: Type[SEInstallError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE
        assert error_class("cause", "action").exit_code == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_an_error_keeps_its_cause_and_action(self, error_class: Type[SEInstallError]) -> None:
        error = error_class("The copy differs.", "Run it again.")
        assert error.cause == "The copy differs."
        assert error.action == "Run it again."

    def test_the_package_re_exports_every_error_in_a_sorted_list(self) -> None:
        assert exception.__all__ == sorted(error.__name__ for error in ALL_ERRORS)
