from __future__ import annotations

from typing import Type

import pytest

import hscaffold.module.board.board.exception as exception_package
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.board.exception import (
    SEBoardCreationError,
    SEBoardCreationFileInvalid,
    SEBoardCreationFileUnwritable,
    SEBoardCreationRoadmapMalformed,
    SEBoardCreationRoadmapMissing,
    SEBoardCreationToolFailed,
    SEBoardCreationToolRefused,
)
from hscaffold.module.board.exception import SEBoardError

EXPECTED_CODES = [
    (SEBoardCreationError, ExitCode.FAILURE),
    (SEBoardCreationFileInvalid, ExitCode.FAILURE),
    (SEBoardCreationFileUnwritable, ExitCode.FAILURE),
    (SEBoardCreationRoadmapMalformed, ExitCode.USAGE),
    (SEBoardCreationRoadmapMissing, ExitCode.USAGE),
    (SEBoardCreationToolFailed, ExitCode.FAILURE),
    (SEBoardCreationToolRefused, ExitCode.USAGE),
]
FAMILY = [item[0] for item in EXPECTED_CODES]
MEMBERS = [item[0] for item in EXPECTED_CODES[1:]]


class TestBoardCreationErrors:
    def test_the_base_error_is_a_board_error(self) -> None:
        assert issubclass(SEBoardCreationError, SEBoardError)

    @pytest.mark.parametrize("error_class", MEMBERS)
    def test_every_creation_error_is_a_creation_error(self, error_class: Type[SEBoardCreationError]) -> None:
        assert issubclass(error_class, SEBoardCreationError)

    @pytest.mark.parametrize("error_class", FAMILY)
    def test_every_creation_error_is_importable_from_the_package(self, error_class: Type[SEBoardCreationError]) -> None:
        assert getattr(exception_package, error_class.__name__) is error_class

    @pytest.mark.parametrize(("error_class", "code"), EXPECTED_CODES)
    def test_every_creation_error_has_its_exit_code(
        self, error_class: Type[SEBoardCreationError], code: ExitCode
    ) -> None:
        assert code == error_class.EXIT_CODE

    @pytest.mark.parametrize("error_class", FAMILY)
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEBoardCreationError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_package_exports_the_seven_names_sorted(self) -> None:
        assert exception_package.__all__ == sorted(error_class.__name__ for error_class in FAMILY)
        assert len(exception_package.__all__) == 7
