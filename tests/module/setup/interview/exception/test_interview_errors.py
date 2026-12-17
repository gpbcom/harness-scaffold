from __future__ import annotations

# Standard library imports
from typing import List, Tuple, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.setup.interview import exception as interview_exceptions
from hscaffold.module.setup.interview.exception import (
    SEInterviewConfirmerMissing,
    SEInterviewError,
    SEInterviewFileInvalid,
    SEInterviewFileMissing,
    SEInterviewFileUnparsable,
    SEInterviewFileUnreadable,
    SEInterviewFragmentRefused,
    SEInterviewMarkersUnreadable,
    SEInterviewOptionsConflict,
    SEInterviewOptionUnknown,
    SEInterviewReasonMissing,
    SEInterviewRecordConflicted,
    SEInterviewRecordMissing,
    SEInterviewRecordUnparsable,
    SEInterviewRecordUnsettled,
    SEInterviewRecordUnwritable,
    SEInterviewToolMissing,
    SEInterviewTopicUnknown,
    SEInterviewVersionMismatch,
)

NAMES: List[str] = [
    "SEInterviewConfirmerMissing",
    "SEInterviewError",
    "SEInterviewFileInvalid",
    "SEInterviewFileMissing",
    "SEInterviewFileUnparsable",
    "SEInterviewFileUnreadable",
    "SEInterviewFragmentRefused",
    "SEInterviewMarkersUnreadable",
    "SEInterviewOptionUnknown",
    "SEInterviewOptionsConflict",
    "SEInterviewReasonMissing",
    "SEInterviewRecordConflicted",
    "SEInterviewRecordMissing",
    "SEInterviewRecordUnparsable",
    "SEInterviewRecordUnsettled",
    "SEInterviewRecordUnwritable",
    "SEInterviewToolMissing",
    "SEInterviewTopicUnknown",
    "SEInterviewVersionMismatch",
]
EXIT_CODES: List[Tuple[Type[SEInterviewError], ExitCode]] = [
    (SEInterviewConfirmerMissing, ExitCode.USAGE),
    (SEInterviewError, ExitCode.FAILURE),
    (SEInterviewFileInvalid, ExitCode.FAILURE),
    (SEInterviewFileMissing, ExitCode.FAILURE),
    (SEInterviewFileUnparsable, ExitCode.FAILURE),
    (SEInterviewFileUnreadable, ExitCode.FAILURE),
    (SEInterviewFragmentRefused, ExitCode.FAILURE),
    (SEInterviewMarkersUnreadable, ExitCode.FAILURE),
    (SEInterviewOptionUnknown, ExitCode.USAGE),
    (SEInterviewOptionsConflict, ExitCode.USAGE),
    (SEInterviewReasonMissing, ExitCode.USAGE),
    (SEInterviewRecordConflicted, ExitCode.FAILURE),
    (SEInterviewRecordMissing, ExitCode.FAILURE),
    (SEInterviewRecordUnparsable, ExitCode.FAILURE),
    (SEInterviewRecordUnsettled, ExitCode.FAILURE),
    (SEInterviewRecordUnwritable, ExitCode.FAILURE),
    (SEInterviewToolMissing, ExitCode.USAGE),
    (SEInterviewTopicUnknown, ExitCode.USAGE),
    (SEInterviewVersionMismatch, ExitCode.FAILURE),
]


class TestInterviewErrors:
    @pytest.mark.parametrize("name", NAMES)
    def test_each_error_is_importable_from_the_package(self, name: str) -> None:
        assert hasattr(interview_exceptions, name)

    def test_the_package_exports_its_names_sorted(self) -> None:
        assert interview_exceptions.__all__ == NAMES
        assert interview_exceptions.__all__ == sorted(interview_exceptions.__all__)

    def test_the_base_error_subclasses_the_engine_error(self) -> None:
        assert issubclass(SEInterviewError, SEError)

    @pytest.mark.parametrize(("error_class", "exit_code"), EXIT_CODES)
    def test_each_error_derives_from_the_family_base_and_has_its_exit_code(
        self, error_class: Type[SEInterviewError], exit_code: ExitCode
    ) -> None:
        assert issubclass(error_class, SEInterviewError)
        assert issubclass(error_class, SEError)
        assert exit_code == error_class.EXIT_CODE
        assert error_class("cause.", "action.").exit_code == exit_code

    @pytest.mark.parametrize(("error_class", "exit_code"), EXIT_CODES)
    def test_each_error_keeps_its_cause_and_its_action(
        self, error_class: Type[SEInterviewError], exit_code: ExitCode
    ) -> None:
        error = error_class("The cause.", "The action.")
        assert error.cause == "The cause."
        assert error.action == "The action."
