from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.release.record import exception as record_exception
from hscaffold.model.module.board.release.record.exception import (
    SEInvalidReleaseRecordException,
    SEReleaseRecordInvalidArtefacts,
    SEReleaseRecordInvalidBranch,
    SEReleaseRecordInvalidCommit,
    SEReleaseRecordInvalidDefinition,
    SEReleaseRecordInvalidPath,
    SEReleaseRecordInvalidSuites,
    SEReleaseRecordInvalidTag,
    SEReleaseRecordInvalidVerdict,
    SEReleaseRecordInvalidVersion,
)


class TestReleaseRecordExceptions:
    def test_the_base_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidReleaseRecordException, SEInvalidModelException)

    @pytest.mark.parametrize(
        "exception",
        [
            SEReleaseRecordInvalidArtefacts,
            SEReleaseRecordInvalidBranch,
            SEReleaseRecordInvalidCommit,
            SEReleaseRecordInvalidDefinition,
            SEReleaseRecordInvalidPath,
            SEReleaseRecordInvalidSuites,
            SEReleaseRecordInvalidTag,
            SEReleaseRecordInvalidVerdict,
            SEReleaseRecordInvalidVersion,
        ],
    )
    def test_each_exception_subclasses_the_base(self, exception: Type[SEInvalidReleaseRecordException]) -> None:
        assert issubclass(exception, SEInvalidReleaseRecordException)

    def test_the_package_re_exports_every_exception_in_a_sorted_list(self) -> None:
        assert record_exception.__all__ == [
            "SEInvalidReleaseRecordException",
            "SEReleaseRecordInvalidArtefacts",
            "SEReleaseRecordInvalidBranch",
            "SEReleaseRecordInvalidCommit",
            "SEReleaseRecordInvalidDefinition",
            "SEReleaseRecordInvalidPath",
            "SEReleaseRecordInvalidSuites",
            "SEReleaseRecordInvalidTag",
            "SEReleaseRecordInvalidVerdict",
            "SEReleaseRecordInvalidVersion",
        ]
