from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.managed.generation.scan import exception as scan_exceptions
from hscaffold.engine.managed.generation.scan.exception import (
    SEScanPatternFileError,
    SEScanPatternFileUnparsable,
    SEScanPatternFileUnreadable,
)

NAMES: List[str] = [
    "SEScanPatternFileError",
    "SEScanPatternFileUnparsable",
    "SEScanPatternFileUnreadable",
]
ALL_ERRORS: List[Type[SEScanPatternFileError]] = [
    SEScanPatternFileError,
    SEScanPatternFileUnparsable,
    SEScanPatternFileUnreadable,
]


class TestScanPatternFileErrors:
    @pytest.mark.parametrize("name", NAMES)
    def test_each_error_is_exported_by_the_package(self, name: str) -> None:
        assert name in scan_exceptions.__all__
        assert hasattr(scan_exceptions, name)

    def test_the_exports_are_sorted(self) -> None:
        assert list(scan_exceptions.__all__) == sorted(scan_exceptions.__all__)

    def test_the_base_is_a_harness_error(self) -> None:
        assert issubclass(SEScanPatternFileError, SEError)

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_is_a_scan_pattern_file_error(self, error_type: Type[SEScanPatternFileError]) -> None:
        assert issubclass(error_type, SEScanPatternFileError)

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_exits_with_failure(self, error_type: Type[SEScanPatternFileError]) -> None:
        assert error_type.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_the_message_is_the_cause_then_the_action_one_per_line(
        self, error_type: Type[SEScanPatternFileError]
    ) -> None:
        error = error_type("The cause.", "The action.")
        assert error.message == "The cause.\nThe action."
        assert error.cause == "The cause."
        assert error.action == "The action."

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_can_be_caught_as_a_scan_pattern_file_error(
        self, error_type: Type[SEScanPatternFileError]
    ) -> None:
        with pytest.raises(SEScanPatternFileError):
            raise error_type("cause.", "action.")
