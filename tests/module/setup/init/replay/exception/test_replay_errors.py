from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.setup.init.replay import exception as replay_exceptions
from hscaffold.module.setup.init.replay.exception import (
    SESetupReplayClashError,
    SESetupReplayConfigElsewhereError,
    SESetupReplayCredentialError,
    SESetupReplayError,
    SESetupReplayFileError,
    SESetupReplayUnknownNameError,
)

SUBCLASSES: List[Type[SESetupReplayError]] = [
    SESetupReplayClashError,
    SESetupReplayConfigElsewhereError,
    SESetupReplayCredentialError,
    SESetupReplayFileError,
    SESetupReplayUnknownNameError,
]
NAMES: List[str] = [
    "SESetupReplayClashError",
    "SESetupReplayConfigElsewhereError",
    "SESetupReplayCredentialError",
    "SESetupReplayError",
    "SESetupReplayFileError",
    "SESetupReplayUnknownNameError",
]


class TestReplayErrors:
    def test_the_family_base_subclasses_the_engine_error(self) -> None:
        assert issubclass(SESetupReplayError, SEError)

    def test_the_family_base_has_the_usage_exit_code(self) -> None:
        assert SESetupReplayError.EXIT_CODE == ExitCode.USAGE

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_each_error_is_a_direct_subclass_of_the_family_base(self, error_class: Type[SESetupReplayError]) -> None:
        assert error_class.__bases__ == (SESetupReplayError,)

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_each_error_has_the_usage_exit_code(self, error_class: Type[SESetupReplayError]) -> None:
        assert error_class("The cause.", "The action.").exit_code == ExitCode.USAGE

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_each_error_keeps_its_cause_and_its_action(self, error_class: Type[SESetupReplayError]) -> None:
        error = error_class("The cause.", "The action.")
        assert error.cause == "The cause."
        assert error.action == "The action."

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_each_error_message_is_the_cause_a_line_break_and_the_action(
        self, error_class: Type[SESetupReplayError]
    ) -> None:
        assert error_class("The cause.", "The action.").message == "The cause.\nThe action."

    def test_the_package_exports_its_six_names_sorted(self) -> None:
        assert replay_exceptions.__all__ == sorted(replay_exceptions.__all__)
        assert sorted(replay_exceptions.__all__) == NAMES
