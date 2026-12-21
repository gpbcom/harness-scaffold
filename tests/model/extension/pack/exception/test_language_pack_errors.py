from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.pack import exception as language_pack_exceptions
from hscaffold.model.extension.pack.exception import (
    SELanguagePackError,
    SELanguagePackSettingsUnreadableError,
    SELanguagePackSettingsUnsupportedError,
    SELanguagePackTargetOutsideError,
    SELanguagePackToolchainUnknownError,
)


class TestLanguagePackErrors:
    def test_the_base_is_an_engine_error(self) -> None:
        assert issubclass(SELanguagePackError, SEError)

    @pytest.mark.parametrize(
        "error_class",
        [
            SELanguagePackSettingsUnreadableError,
            SELanguagePackSettingsUnsupportedError,
            SELanguagePackTargetOutsideError,
            SELanguagePackToolchainUnknownError,
        ],
    )
    def test_each_subclass_is_a_language_pack_error(self, error_class: Type[SELanguagePackError]) -> None:
        assert issubclass(error_class, SELanguagePackError)

    def test_an_unsupported_file_error_is_an_unreadable_settings_error(self) -> None:
        assert issubclass(SELanguagePackSettingsUnsupportedError, SELanguagePackSettingsUnreadableError)

    def test_an_unsupported_file_error_keeps_pack_id_cause_and_action(self) -> None:
        error = SELanguagePackSettingsUnsupportedError(" python ", " A cause. ", " An action. ")

        assert error.pack_id == "python"
        assert error.cause == "A cause."
        assert error.action == "An action."

    def test_the_pack_id_is_stored_stripped(self) -> None:
        error = SELanguagePackError("  python ", "A cause.", "An action.")

        assert error.pack_id == "python"

    def test_cause_action_and_message_come_out_as_in_the_base_exception(self) -> None:
        error = SELanguagePackError("python", " A cause. ", " An action. ")

        assert error.cause == "A cause."
        assert error.action == "An action."
        assert error.message == "A cause.\nAn action."
        assert str(error) == "A cause.\nAn action."

    @pytest.mark.parametrize(
        "error_class",
        [
            SELanguagePackError,
            SELanguagePackSettingsUnreadableError,
            SELanguagePackSettingsUnsupportedError,
            SELanguagePackTargetOutsideError,
        ],
    )
    def test_these_errors_exit_with_failure(self, error_class: Type[SELanguagePackError]) -> None:
        error = error_class("python", "A cause.", "An action.")

        assert error.exit_code == ExitCode.FAILURE
        assert error.exit_code == 1

    def test_an_unknown_toolchain_exits_with_usage(self) -> None:
        error = SELanguagePackToolchainUnknownError("python", "A cause.", "An action.")

        assert error.exit_code == ExitCode.USAGE
        assert error.exit_code == 2

    def test_the_package_re_exports_the_six_classes_in_a_sorted_all(self) -> None:
        names: List[str] = [
            "SELanguagePackCommandsRefusedError",
            "SELanguagePackError",
            "SELanguagePackSettingsUnreadableError",
            "SELanguagePackSettingsUnsupportedError",
            "SELanguagePackTargetOutsideError",
            "SELanguagePackToolchainUnknownError",
        ]

        assert list(language_pack_exceptions.__all__) == sorted(names)
