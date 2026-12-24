from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.exception import SEBoardError
from hscaffold.module.board.move import exception
from hscaffold.module.board.move.exception import (
    SEBoardMoveCacheUnwritable,
    SEBoardMoveError,
    SEBoardMovePaceInvalid,
)

ERROR_CLASSES = [SEBoardMoveError, SEBoardMoveCacheUnwritable, SEBoardMovePaceInvalid]


class TestBoardMoveErrors:
    def test_the_base_error_is_a_board_error(self) -> None:
        assert issubclass(SEBoardMoveError, SEBoardError)

    def test_an_unwritable_cache_is_a_move_error(self) -> None:
        assert issubclass(SEBoardMoveCacheUnwritable, SEBoardMoveError)

    def test_an_invalid_pace_is_a_move_error(self) -> None:
        assert issubclass(SEBoardMovePaceInvalid, SEBoardMoveError)

    @pytest.mark.parametrize("error_class", ERROR_CLASSES)
    def test_every_move_error_fails(self, error_class: Type[SEBoardMoveError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", ERROR_CLASSES)
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEBoardMoveError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_package_exports_every_error_in_a_sorted_list(self) -> None:
        assert exception.__all__ == sorted(exception.__all__)
        assert {error_class.__name__ for error_class in ERROR_CLASSES} <= set(exception.__all__)
