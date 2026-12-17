from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.setup import exception as setup_exceptions
from hscaffold.module.setup.exception import (
    SEInterviewError,
    SEInterviewFileInvalid,
    SEInterviewFileMissing,
    SEInterviewFileUnparsable,
    SEInterviewFileUnreadable,
    SEInterviewFragmentRefused,
    SEInterviewVersionMismatch,
)

NAMES: List[str] = [
    "SEInterviewError",
    "SEInterviewFileInvalid",
    "SEInterviewFileMissing",
    "SEInterviewFileUnparsable",
    "SEInterviewFileUnreadable",
    "SEInterviewFragmentRefused",
    "SEInterviewVersionMismatch",
]
ERRORS: List[Type[SEInterviewError]] = [
    SEInterviewError,
    SEInterviewFileInvalid,
    SEInterviewFileMissing,
    SEInterviewFileUnparsable,
    SEInterviewFileUnreadable,
    SEInterviewFragmentRefused,
    SEInterviewVersionMismatch,
]


class TestInterviewErrors:
    @pytest.mark.parametrize("name", NAMES)
    def test_each_error_is_importable_from_the_package(self, name: str) -> None:
        assert hasattr(setup_exceptions, name)

    def test_the_package_exports_its_names_sorted(self) -> None:
        for name in NAMES:
            assert name in setup_exceptions.__all__
        assert setup_exceptions.__all__ == sorted(setup_exceptions.__all__)

    def test_the_base_error_subclasses_the_engine_error(self) -> None:
        assert issubclass(SEInterviewError, SEError)

    @pytest.mark.parametrize("error_class", ERRORS)
    def test_each_error_derives_from_the_family_base(self, error_class: Type[SEInterviewError]) -> None:
        assert issubclass(error_class, SEInterviewError)
        assert issubclass(error_class, SEError)

    @pytest.mark.parametrize("error_class", ERRORS)
    def test_each_error_has_the_failure_exit_code(self, error_class: Type[SEInterviewError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE
        assert error_class("cause.", "action.").exit_code == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", ERRORS)
    def test_each_error_keeps_its_cause_and_its_action(self, error_class: Type[SEInterviewError]) -> None:
        error = error_class("The cause.", "The action.")
        assert error.cause == "The cause."
        assert error.action == "The action."
        assert "The cause." in str(error)
        assert "The action." in str(error)
