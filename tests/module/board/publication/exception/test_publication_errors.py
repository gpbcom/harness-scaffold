from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.exception import SEBoardError
from hscaffold.module.board.publication import exception as publication_exception
from hscaffold.module.board.publication.exception import (
    SEPublicationAutomergeRefused,
    SEPublicationBodyUnreadable,
    SEPublicationBranchRefused,
    SEPublicationCredentialMissing,
    SEPublicationError,
    SEPublicationPullRequestRefused,
    SEPublicationPushFailed,
)

EXPECTED_CODES = [
    (SEPublicationError, ExitCode.FAILURE),
    (SEPublicationAutomergeRefused, ExitCode.FAILURE),
    (SEPublicationBodyUnreadable, ExitCode.USAGE),
    (SEPublicationBranchRefused, ExitCode.USAGE),
    (SEPublicationCredentialMissing, ExitCode.FAILURE),
    (SEPublicationPullRequestRefused, ExitCode.FAILURE),
    (SEPublicationPushFailed, ExitCode.FAILURE),
]

ERROR_CLASSES = [item[0] for item in EXPECTED_CODES]


class TestPublicationErrors:
    def test_the_base_error_is_a_board_error(self) -> None:
        assert issubclass(SEPublicationError, SEBoardError)
        assert issubclass(SEBoardError, SEError)

    @pytest.mark.parametrize("error_class", ERROR_CLASSES)
    def test_every_publication_error_is_a_publication_error(self, error_class: Type[SEPublicationError]) -> None:
        assert issubclass(error_class, SEPublicationError)

    @pytest.mark.parametrize(("error_class", "code"), EXPECTED_CODES)
    def test_every_publication_error_has_its_exit_code(
        self, error_class: Type[SEPublicationError], code: ExitCode
    ) -> None:
        assert code == error_class.EXIT_CODE

    @pytest.mark.parametrize("error_class", ERROR_CLASSES)
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEPublicationError]) -> None:
        error = error_class("The cause.", "The action.")

        assert "The cause." in str(error)
        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_package_exports_the_seven_errors_sorted(self) -> None:
        expected = sorted(error_class.__name__ for error_class in ERROR_CLASSES)

        assert publication_exception.__all__ == expected
