from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.people.settings import exception as settings_exceptions
from hscaffold.core.config.people.settings.exception import (
    SEPersonalSettingsError,
    SEPersonalSettingsInvalid,
    SEPersonalSettingsUnreadable,
    SEPersonalSettingsUnwritable,
)
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode

ALL_ERRORS: List[Type[SEPersonalSettingsError]] = [
    SEPersonalSettingsError,
    SEPersonalSettingsInvalid,
    SEPersonalSettingsUnreadable,
    SEPersonalSettingsUnwritable,
]


class TestPersonalSettingsErrors:
    def test_the_package_exports_exactly_its_errors_sorted(self) -> None:
        assert settings_exceptions.__all__ == sorted(error_type.__name__ for error_type in ALL_ERRORS)

    def test_the_base_is_an_engine_error(self) -> None:
        assert issubclass(SEPersonalSettingsError, SEError)

    @pytest.mark.parametrize(
        "error_type", [SEPersonalSettingsInvalid, SEPersonalSettingsUnreadable, SEPersonalSettingsUnwritable]
    )
    def test_each_error_is_caught_as_a_personal_settings_error(self, error_type: Type[SEPersonalSettingsError]) -> None:
        assert issubclass(error_type, SEPersonalSettingsError)

    def test_an_invalid_file_exits_with_usage(self) -> None:
        assert SEPersonalSettingsInvalid.EXIT_CODE == ExitCode.USAGE
