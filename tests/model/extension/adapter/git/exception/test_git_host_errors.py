from __future__ import annotations

# Standard library imports
from inspect import signature
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.adapter.git import exception as git_exceptions
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEGitHostNotFoundError,
    SEGitHostRateLimitedError,
    SEGitHostRefusedError,
    SEGitHostReservedError,
    SEGitHostUnauthorizedError,
    SEGitHostUnreachableError,
)

SUBCLASSES = [
    SEGitHostNotFoundError,
    SEGitHostRateLimitedError,
    SEGitHostRefusedError,
    SEGitHostReservedError,
    SEGitHostUnauthorizedError,
    SEGitHostUnreachableError,
]


class TestGitHostErrors:
    def test_the_family_base_is_an_error(self) -> None:
        assert issubclass(SEGitHostError, SEError)

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_every_error_derives_from_the_family_base(self, error_class: Type[SEGitHostError]) -> None:
        assert issubclass(error_class, SEGitHostError)

    @pytest.mark.parametrize("error_class", [SEGitHostError, *SUBCLASSES])
    def test_the_adapter_id_and_the_operation_are_stored_stripped(self, error_class: Type[SEGitHostError]) -> None:
        error = error_class("  github ", " merge-pull-request  ", "Cause.", "Action.")

        assert error.adapter_id == "github"
        assert error.operation == "merge-pull-request"

    @pytest.mark.parametrize("error_class", [SEGitHostError, *SUBCLASSES])
    def test_the_message_is_the_cause_and_the_action_on_two_lines(self, error_class: Type[SEGitHostError]) -> None:
        error = error_class("github", "open-pull-request", " The cause. ", " The action. ")

        assert error.message == "The cause.\nThe action."
        assert str(error) == "The cause.\nThe action."

    @pytest.mark.parametrize("error_class", [SEGitHostError, *SUBCLASSES])
    def test_the_exit_code_is_a_failure(self, error_class: Type[SEGitHostError]) -> None:
        assert error_class("github", "open-pull-request", "Cause.", "Action.").exit_code is ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [SEGitHostError, SEGitHostRateLimitedError])
    def test_a_new_error_carries_no_wait(self, error_class: Type[SEGitHostError]) -> None:
        assert error_class("github", "list-items", "Cause.", "Action.").wait_s is None

    @pytest.mark.parametrize("error_class", [SEGitHostError, SEGitHostRateLimitedError])
    def test_the_wait_the_service_asked_for_reads_back_once_set(self, error_class: Type[SEGitHostError]) -> None:
        error = error_class("github", "list-items", "Cause.", "Action.")
        assert error.wait_s is None

        error.wait_s = 2.5

        assert error.wait_s == 2.5

    @pytest.mark.parametrize("error_class", [SEGitHostError, SEGitHostRateLimitedError])
    def test_the_wait_is_not_a_parameter_of_the_constructor(self, error_class: Type[SEGitHostError]) -> None:
        assert list(signature(error_class).parameters) == ["adapter_id", "operation", "cause", "action"]

    def test_the_package_exports_the_git_host_and_pipeline_read_classes_in_a_sorted_all(self) -> None:
        assert list(git_exceptions.__all__) == sorted(git_exceptions.__all__)
        assert {name for name in git_exceptions.__all__ if name.startswith("SEGitHost")} == {
            "SEGitHostError",
            "SEGitHostNotFoundError",
            "SEGitHostRateLimitedError",
            "SEGitHostRefusedError",
            "SEGitHostReservedError",
            "SEGitHostUnauthorizedError",
            "SEGitHostUnreachableError",
        }
