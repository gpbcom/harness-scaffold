from __future__ import annotations

# Standard library imports
from inspect import signature
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.adapter.pm import exception as pm_exceptions
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolClaimedError,
    SEProjectToolColumnError,
    SEProjectToolError,
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolTransitionError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)

SUBCLASSES: List[Type[SEProjectToolError]] = [
    SEProjectToolClaimedError,
    SEProjectToolColumnError,
    SEProjectToolRateLimitedError,
    SEProjectToolRefusedError,
    SEProjectToolTransitionError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
]
ALL: List[Type[SEProjectToolError]] = [SEProjectToolError, *SUBCLASSES]


class TestProjectToolErrors:
    def test_the_family_base_is_an_error(self) -> None:
        assert issubclass(SEProjectToolError, SEError)

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_every_subclass_derives_from_the_family_base(self, error_class: Type[SEProjectToolError]) -> None:
        assert issubclass(error_class, SEProjectToolError)

    @pytest.mark.parametrize("error_class", ALL)
    def test_the_adapter_id_and_the_operation_are_stored_stripped(self, error_class: Type[SEProjectToolError]) -> None:
        error = error_class("  github ", " list_items\n", "Cause.", "Action.")
        assert error.adapter_id == "github"
        assert error.operation == "list_items"

    @pytest.mark.parametrize("error_class", ALL)
    def test_the_cause_and_the_action_are_stored_stripped(self, error_class: Type[SEProjectToolError]) -> None:
        error = error_class("github", "list_items", " The cause. ", " The action. ")
        assert error.cause == "The cause."
        assert error.action == "The action."

    @pytest.mark.parametrize("error_class", ALL)
    def test_the_message_is_the_cause_and_the_action_on_two_lines(self, error_class: Type[SEProjectToolError]) -> None:
        error = error_class("github", "list_items", " The cause. ", " The action. ")
        assert str(error) == "The cause.\nThe action."

    @pytest.mark.parametrize("error_class", ALL)
    def test_the_exit_code_is_failure(self, error_class: Type[SEProjectToolError]) -> None:
        assert error_class("github", "list_items", "Cause.", "Action.").exit_code is ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [SEProjectToolError, SEProjectToolRateLimitedError])
    def test_a_new_error_carries_no_wait(self, error_class: Type[SEProjectToolError]) -> None:
        assert error_class("github", "list-items", "Cause.", "Action.").wait_s is None

    @pytest.mark.parametrize("error_class", [SEProjectToolError, SEProjectToolRateLimitedError])
    def test_the_wait_the_service_asked_for_reads_back_once_set(self, error_class: Type[SEProjectToolError]) -> None:
        error = error_class("github", "list-items", "Cause.", "Action.")
        assert error.wait_s is None

        error.wait_s = 2.5

        assert error.wait_s == 2.5

    @pytest.mark.parametrize("error_class", [SEProjectToolError, SEProjectToolRateLimitedError])
    def test_the_wait_is_not_a_parameter_of_the_constructor(self, error_class: Type[SEProjectToolError]) -> None:
        assert list(signature(error_class).parameters) == ["adapter_id", "operation", "cause", "action"]

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_every_subclass_is_exported_by_the_package(self, error_class: Type[SEProjectToolError]) -> None:
        assert getattr(pm_exceptions, error_class.__name__) is error_class

    def test_the_package_exports_the_eight_classes_sorted(self) -> None:
        assert pm_exceptions.__all__ == sorted(error_class.__name__ for error_class in ALL)
