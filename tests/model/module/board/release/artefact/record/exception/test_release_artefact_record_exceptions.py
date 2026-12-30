from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.release.artefact.record import exception as package
from hscaffold.model.module.board.release.artefact.record.exception import (
    SEInvalidReleaseArtefactRecordException,
    SEReleaseArtefactRecordInvalidAddress,
    SEReleaseArtefactRecordInvalidFile,
    SEReleaseArtefactRecordInvalidKind,
    SEReleaseArtefactRecordInvalidName,
    SEReleaseArtefactRecordInvalidPublishTo,
    SEReleaseArtefactRecordInvalidSha256,
    SEReleaseArtefactRecordInvalidState,
)

FIELD_EXCEPTIONS: List[Type[Exception]] = [
    SEReleaseArtefactRecordInvalidAddress,
    SEReleaseArtefactRecordInvalidFile,
    SEReleaseArtefactRecordInvalidKind,
    SEReleaseArtefactRecordInvalidName,
    SEReleaseArtefactRecordInvalidPublishTo,
    SEReleaseArtefactRecordInvalidSha256,
    SEReleaseArtefactRecordInvalidState,
]


class TestReleaseArtefactRecordExceptions:
    @pytest.mark.parametrize("exception", FIELD_EXCEPTIONS)
    def test_each_exception_is_an_invalid_record_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidReleaseArtefactRecordException)

    def test_the_base_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidReleaseArtefactRecordException, SEInvalidModelException)

    def test_the_package_exports_every_exception_in_order(self) -> None:
        expected: List[Type[Exception]] = [SEInvalidReleaseArtefactRecordException, *FIELD_EXCEPTIONS]

        assert package.__all__ == sorted(kind.__name__ for kind in expected)
        assert [getattr(package, kind.__name__) for kind in expected] == expected
