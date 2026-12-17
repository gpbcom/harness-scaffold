from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.managed.override.merge import exception as merge_exceptions
from hscaffold.engine.managed.override.merge.exception import (
    SEMergeBaseUnreadable,
    SEMergeBaseUnwritable,
    SEMergeChoicesInvalid,
    SEMergeError,
)

NAMES: List[str] = ["SEMergeBaseUnreadable", "SEMergeBaseUnwritable", "SEMergeChoicesInvalid", "SEMergeError"]
SUBCLASSES: List[Type[SEMergeError]] = [SEMergeBaseUnreadable, SEMergeBaseUnwritable, SEMergeChoicesInvalid]
ALL_ERRORS: List[Type[SEMergeError]] = [SEMergeError, *SUBCLASSES]


class TestMergeErrors:
    @pytest.mark.parametrize("name", NAMES)
    def test_each_error_is_exported_by_the_package(self, name: str) -> None:
        assert name in merge_exceptions.__all__
        assert hasattr(merge_exceptions, name)

    def test_the_exports_are_sorted(self) -> None:
        assert list(merge_exceptions.__all__) == sorted(merge_exceptions.__all__)

    def test_the_base_is_a_harness_error(self) -> None:
        assert issubclass(SEMergeError, SEError)

    @pytest.mark.parametrize("error_type", SUBCLASSES)
    def test_each_error_is_a_merge_error(self, error_type: Type[SEMergeError]) -> None:
        assert issubclass(error_type, SEMergeError)

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_exits_with_failure(self, error_type: Type[SEMergeError]) -> None:
        assert error_type.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_the_message_is_the_cause_then_the_action_one_per_line(self, error_type: Type[SEMergeError]) -> None:
        error = error_type("The cause.", "The action.")
        assert error.message == "The cause.\nThe action."
        assert error.cause == "The cause."
        assert error.action == "The action."

    @pytest.mark.parametrize("error_type", SUBCLASSES)
    def test_each_error_can_be_caught_as_a_merge_error(self, error_type: Type[SEMergeError]) -> None:
        with pytest.raises(SEMergeError):
            raise error_type("cause.", "action.")
