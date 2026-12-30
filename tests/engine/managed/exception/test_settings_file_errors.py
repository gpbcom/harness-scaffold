from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.managed import exception as managed_exceptions
from hscaffold.engine.managed.exception import (
    SESettingsFileError,
    SESettingsFileUnparsable,
    SESettingsFileUnreadable,
    SESettingsFileUnsupported,
    SESettingsFileUnwritable,
    SESettingsSpecUnreadable,
)

NAMES: List[str] = [
    "SESettingsFileError",
    "SESettingsFileUnparsable",
    "SESettingsFileUnreadable",
    "SESettingsFileUnsupported",
    "SESettingsFileUnwritable",
    "SESettingsSpecUnreadable",
]
ALL_ERRORS: List[Type[SESettingsFileError]] = [
    SESettingsFileError,
    SESettingsFileUnparsable,
    SESettingsFileUnreadable,
    SESettingsFileUnsupported,
    SESettingsFileUnwritable,
    SESettingsSpecUnreadable,
]


class TestSettingsFileErrors:
    @pytest.mark.parametrize("name", NAMES)
    def test_each_error_is_exported_by_the_package(self, name: str) -> None:
        assert name in managed_exceptions.__all__
        assert hasattr(managed_exceptions, name)

    def test_the_exports_stay_sorted(self) -> None:
        assert managed_exceptions.__all__ == sorted(managed_exceptions.__all__)

    def test_the_base_is_a_harness_error(self) -> None:
        assert issubclass(SESettingsFileError, SEError)

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_is_a_settings_file_error(self, error_type: Type[SESettingsFileError]) -> None:
        assert issubclass(error_type, SESettingsFileError)

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_exits_with_failure(self, error_type: Type[SESettingsFileError]) -> None:
        assert error_type.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_the_message_is_the_cause_then_the_action_one_per_line(self, error_type: Type[SESettingsFileError]) -> None:
        error = error_type("The cause.", "The action.")
        assert error.message == "The cause.\nThe action."
        assert error.cause == "The cause."
        assert error.action == "The action."

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_can_be_caught_as_a_settings_file_error(self, error_type: Type[SESettingsFileError]) -> None:
        with pytest.raises(SESettingsFileError):
            raise error_type("cause.", "action.")
