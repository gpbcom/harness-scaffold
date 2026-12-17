from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text import exception as text_exceptions
from hscaffold.core.file.text.exception import (
    SETextFileError,
    SETextFileLeftoverStuck,
    SETextFileUnreadable,
    SETextFileUnwritable,
)

NAMES: List[str] = [
    "SETextFileError",
    "SETextFileLeftoverStuck",
    "SETextFileUnreadable",
    "SETextFileUnwritable",
]
ALL_ERRORS: List[Type[SETextFileError]] = [
    SETextFileError,
    SETextFileLeftoverStuck,
    SETextFileUnreadable,
    SETextFileUnwritable,
]


class TestTextFileErrors:
    @pytest.mark.parametrize("name", NAMES)
    def test_each_error_is_exported_by_the_package(self, name: str) -> None:
        assert name in text_exceptions.__all__
        assert hasattr(text_exceptions, name)

    def test_the_base_is_a_harness_error(self) -> None:
        assert issubclass(SETextFileError, SEError)

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_is_a_text_file_error(self, error_type: Type[SETextFileError]) -> None:
        assert issubclass(error_type, SETextFileError)

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_exits_with_failure(self, error_type: Type[SETextFileError]) -> None:
        assert error_type.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_the_message_is_the_cause_then_the_action_one_per_line(self, error_type: Type[SETextFileError]) -> None:
        error = error_type("The cause.", "The action.")
        assert error.message == "The cause.\nThe action."
        assert error.cause == "The cause."
        assert error.action == "The action."

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_can_be_caught_as_a_text_file_error(self, error_type: Type[SETextFileError]) -> None:
        with pytest.raises(SETextFileError):
            raise error_type("cause.", "action.")
