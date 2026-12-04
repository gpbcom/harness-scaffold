from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.exceptions import SEError
from hscaffold.exceptions.enums import ExitCode
from hscaffold.managed import exceptions as managed_exceptions
from hscaffold.managed.exceptions import SEGenerationError, SEGenerationFileUnwritable

ALL_ERRORS: List[Type[SEGenerationError]] = [SEGenerationError, SEGenerationFileUnwritable]


class TestGenerationErrors:
    def test_the_family_base_is_an_error(self) -> None:
        assert issubclass(SEGenerationError, SEError)

    def test_the_unwritable_file_error_belongs_to_the_family(self) -> None:
        assert issubclass(SEGenerationFileUnwritable, SEGenerationError)

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_each_error_exits_with_failure(self, error_class: Type[SEGenerationError]) -> None:
        assert error_class("cause.", "action.").exit_code == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_the_message_is_the_cause_and_the_action_on_two_lines(self, error_class: Type[SEGenerationError]) -> None:
        error = error_class("The cause.", "The action.")
        assert error.cause == "The cause."
        assert error.message == "The cause.\nThe action."

    @pytest.mark.parametrize("name", ["SEGenerationError", "SEGenerationFileUnwritable"])
    def test_each_error_is_exported_by_the_package(self, name: str) -> None:
        assert name in managed_exceptions.__all__
