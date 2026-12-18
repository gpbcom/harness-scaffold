from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.app import exception as app_exceptions
from hscaffold.core.config.app.exception import (
    SEAppConfigError,
    SEAppConfigSectionMissing,
    SEAppConfigUnreadable,
)
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode

ALL_ERRORS: List[Type[SEAppConfigError]] = [SEAppConfigError, SEAppConfigSectionMissing, SEAppConfigUnreadable]


class TestAppConfigErrors:
    def test_the_package_exports_exactly_its_errors_sorted(self) -> None:
        assert app_exceptions.__all__ == sorted(error_type.__name__ for error_type in ALL_ERRORS)

    def test_the_base_is_an_engine_error(self) -> None:
        assert issubclass(SEAppConfigError, SEError)

    @pytest.mark.parametrize("error_type", [SEAppConfigSectionMissing, SEAppConfigUnreadable])
    def test_each_error_is_caught_as_an_app_config_error(self, error_type: Type[SEAppConfigError]) -> None:
        assert issubclass(error_type, SEAppConfigError)

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_exits_with_failure(self, error_type: Type[SEAppConfigError]) -> None:
        assert error_type.EXIT_CODE == ExitCode.FAILURE
