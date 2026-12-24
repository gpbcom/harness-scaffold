from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.exception import SEBoardError
from hscaffold.module.board.sync import exception
from hscaffold.module.board.sync.exception import SEBoardSyncError, SEBoardSyncToolFailed

ERROR_CLASSES = [SEBoardSyncError, SEBoardSyncToolFailed]


class TestBoardSyncErrors:
    def test_the_base_error_is_a_board_error(self) -> None:
        assert issubclass(SEBoardSyncError, SEBoardError)

    def test_a_tool_that_cannot_be_read_is_a_sync_error(self) -> None:
        assert issubclass(SEBoardSyncToolFailed, SEBoardSyncError)

    @pytest.mark.parametrize("error_class", ERROR_CLASSES)
    def test_every_sync_error_fails(self, error_class: Type[SEBoardSyncError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", ERROR_CLASSES)
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEBoardSyncError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_package_exports_every_error_in_a_sorted_list(self) -> None:
        assert exception.__all__ == sorted(exception.__all__)
        assert {error_class.__name__ for error_class in ERROR_CLASSES} <= set(exception.__all__)
