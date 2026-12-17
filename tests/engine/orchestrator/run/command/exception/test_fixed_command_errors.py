from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.run.command import exception as orchestrator_exceptions
from hscaffold.engine.orchestrator.run.command.exception import SEFixedCommandError, SEFixedCommandUnstartable

ALL_ERRORS: List[Type[SEFixedCommandError]] = [SEFixedCommandError, SEFixedCommandUnstartable]


class TestFixedCommandErrors:
    def test_the_family_base_is_an_error(self) -> None:
        assert issubclass(SEFixedCommandError, SEError)

    def test_the_unstartable_error_belongs_to_the_family(self) -> None:
        assert issubclass(SEFixedCommandUnstartable, SEFixedCommandError)

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_each_error_exits_with_failure(self, error_class: Type[SEFixedCommandError]) -> None:
        assert error_class("cause.", "action.").exit_code == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_the_message_is_the_cause_and_the_action_on_two_lines(self, error_class: Type[SEFixedCommandError]) -> None:
        error = error_class("The cause.", "The action.")
        assert error.cause == "The cause."
        assert error.message == "The cause.\nThe action."

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_each_error_is_exported_by_the_package(self, error_class: Type[SEFixedCommandError]) -> None:
        assert error_class.__name__ in orchestrator_exceptions.__all__
