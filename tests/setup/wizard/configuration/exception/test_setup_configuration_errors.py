from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.exception import SEError
from hscaffold.exception.enums import ExitCode
from hscaffold.module.setup.wizard.configuration import exception as configuration_exceptions
from hscaffold.module.setup.wizard.configuration.exception import (
    SESetupConfigurationError,
    SESetupConfigurationIncompleteError,
)

ALL_ERRORS: List[Type[SESetupConfigurationError]] = [SESetupConfigurationError, SESetupConfigurationIncompleteError]


class TestSetupConfigurationErrors:
    def test_the_package_exports_its_errors_sorted(self) -> None:
        assert configuration_exceptions.__all__ == sorted(configuration_exceptions.__all__)
        assert set(configuration_exceptions.__all__) == {
            "SESetupConfigurationError",
            "SESetupConfigurationIncompleteError",
        }

    def test_the_base_is_a_harness_error(self) -> None:
        assert issubclass(SESetupConfigurationError, SEError)

    def test_the_incomplete_error_is_a_configuration_error(self) -> None:
        assert issubclass(SESetupConfigurationIncompleteError, SESetupConfigurationError)

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_exits_with_failure(self, error_type: Type[SESetupConfigurationError]) -> None:
        assert error_type.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_keeps_its_cause_and_its_action(self, error_type: Type[SESetupConfigurationError]) -> None:
        error = error_type("The cause.", "The action.")
        assert error.cause == "The cause."
        assert error.action == "The action."
