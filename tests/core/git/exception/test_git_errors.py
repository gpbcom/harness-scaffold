from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.git import exception as git_exceptions
from hscaffold.core.git.exception import SEGitError

ALL_ERRORS: List[Type[SEGitError]] = [SEGitError]


class TestGitErrors:
    def test_the_package_exports_exactly_its_errors(self) -> None:
        assert git_exceptions.__all__ == [error_type.__name__ for error_type in ALL_ERRORS]

    def test_the_base_is_a_harness_error(self) -> None:
        assert issubclass(SEGitError, SEError)

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_exits_with_failure(self, error_type: Type[SEGitError]) -> None:
        assert error_type.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_is_caught_as_a_git_error(self, error_type: Type[SEGitError]) -> None:
        with pytest.raises(SEGitError) as caught:
            raise error_type("The cause.", "The action.")
        assert caught.value.message == "The cause.\nThe action."
