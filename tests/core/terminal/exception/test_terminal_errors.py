from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal import exception as terminal_exceptions
from hscaffold.core.terminal.exception import (
    SETerminalError,
    SETerminalNonInteractiveError,
    SETerminalProgressError,
    SETerminalUnknownIconError,
)

NAMES: List[str] = [
    "SETerminalError",
    "SETerminalNonInteractiveError",
    "SETerminalProgressError",
    "SETerminalUnknownIconError",
]
ALL_ERRORS: List[Type[SETerminalError]] = [
    SETerminalError,
    SETerminalNonInteractiveError,
    SETerminalProgressError,
    SETerminalUnknownIconError,
]
FAILURE_ERRORS: List[Type[SETerminalError]] = [
    SETerminalError,
    SETerminalProgressError,
    SETerminalUnknownIconError,
]


class TestTerminalErrors:
    @pytest.mark.parametrize("name", NAMES)
    def test_each_error_is_importable_from_the_package(self, name: str) -> None:
        assert hasattr(terminal_exceptions, name)

    def test_the_package_exports_the_four_names_sorted(self) -> None:
        assert terminal_exceptions.__all__ == NAMES
        assert terminal_exceptions.__all__ == sorted(terminal_exceptions.__all__)

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_is_a_terminal_error(self, error_type: Type[SETerminalError]) -> None:
        assert issubclass(error_type, SETerminalError)

    def test_the_base_is_a_harness_error(self) -> None:
        assert issubclass(SETerminalError, SEError)

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_keeps_its_cause_and_action(self, error_type: Type[SETerminalError]) -> None:
        error = error_type("The cause.", "The action.")
        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_a_prompt_without_anyone_to_answer_exits_with_usage(self) -> None:
        assert SETerminalNonInteractiveError("cause.", "action.").exit_code == ExitCode.USAGE
        assert ExitCode.USAGE == 2

    @pytest.mark.parametrize("error_type", FAILURE_ERRORS)
    def test_the_other_errors_exit_with_failure(self, error_type: Type[SETerminalError]) -> None:
        assert error_type("cause.", "action.").exit_code == ExitCode.FAILURE

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_can_be_raised_and_caught_as_a_terminal_error(self, error_type: Type[SETerminalError]) -> None:
        with pytest.raises(SETerminalError):
            raise error_type("cause.", "action.")
