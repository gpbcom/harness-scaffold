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
    SEGenerationError,
    SEGenerationFileUnwritable,
    SEGenerationPackClash,
    SEGenerationPackFolderClash,
    SEGenerationPackOutsideFolders,
)

FAILURE_ERRORS: List[Type[SEGenerationError]] = [
    SEGenerationError,
    SEGenerationFileUnwritable,
    SEGenerationPackOutsideFolders,
]
USAGE_ERRORS: List[Type[SEGenerationError]] = [SEGenerationPackClash, SEGenerationPackFolderClash]
ALL_ERRORS: List[Type[SEGenerationError]] = [*FAILURE_ERRORS, *USAGE_ERRORS]


class TestGenerationErrors:
    def test_the_family_base_is_an_error(self) -> None:
        assert issubclass(SEGenerationError, SEError)

    def test_the_unwritable_file_error_belongs_to_the_family(self) -> None:
        assert issubclass(SEGenerationFileUnwritable, SEGenerationError)

    @pytest.mark.parametrize("error_class", [*USAGE_ERRORS, SEGenerationPackOutsideFolders])
    def test_the_new_errors_belong_to_the_family(self, error_class: Type[SEGenerationError]) -> None:
        assert issubclass(error_class, SEGenerationError)

    @pytest.mark.parametrize("error_class", USAGE_ERRORS)
    def test_each_clash_error_exits_with_usage(self, error_class: Type[SEGenerationError]) -> None:
        assert error_class("cause.", "action.").exit_code == ExitCode.USAGE

    @pytest.mark.parametrize("error_class", FAILURE_ERRORS)
    def test_each_error_exits_with_failure(self, error_class: Type[SEGenerationError]) -> None:
        assert error_class("cause.", "action.").exit_code == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_the_message_is_the_cause_and_the_action_on_two_lines(self, error_class: Type[SEGenerationError]) -> None:
        error = error_class("The cause.", "The action.")
        assert error.cause == "The cause."
        assert error.message == "The cause.\nThe action."

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_each_error_is_exported_by_the_package(self, error_class: Type[SEGenerationError]) -> None:
        assert error_class.__name__ in managed_exceptions.__all__

    def test_the_exported_names_are_sorted(self) -> None:
        assert managed_exceptions.__all__ == sorted(managed_exceptions.__all__)
