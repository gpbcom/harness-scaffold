from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.exception import SEAdoptionError
from hscaffold.module.adoption.ticket import exception
from hscaffold.module.adoption.ticket.exception import (
    SECarryAgentConfirmationError,
    SECarryError,
    SECarryLiveRunError,
    SECarryPlanChangedError,
    SECarryUnreadableError,
    SECarryWriteError,
)

SUBCLASSES: List[Type[SECarryError]] = [
    SECarryAgentConfirmationError,
    SECarryLiveRunError,
    SECarryPlanChangedError,
    SECarryUnreadableError,
    SECarryWriteError,
]
ERRORS: List[Type[SECarryError]] = [SECarryError, *SUBCLASSES]


class TestCarryErrors:
    def test_the_base_error_is_an_adoption_error(self) -> None:
        assert issubclass(SECarryError, SEAdoptionError)
        assert issubclass(SECarryError, SEError)

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_each_error_subclasses_the_carry_error(self, error_class: Type[SECarryError]) -> None:
        assert issubclass(error_class, SECarryError)

    @pytest.mark.parametrize("error_class", ERRORS)
    def test_each_error_exits_with_the_failure_code(self, error_class: Type[SECarryError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE
        assert error_class("cause", "action").exit_code == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", ERRORS)
    def test_an_error_keeps_its_cause_and_action_and_builds_its_message(self, error_class: Type[SECarryError]) -> None:
        error = error_class("A run is live.", "Wait for it.")
        assert error.cause == "A run is live."
        assert error.action == "Wait for it."
        assert error.message == "A run is live.\nWait for it."

    def test_the_package_exports_every_error_in_a_sorted_list(self) -> None:
        names = sorted(error_class.__name__ for error_class in ERRORS)
        assert exception.__all__ == names
