from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.exception import SEBoardConfigRefused, SEBoardError, SEBoardModuleOff

EXPECTED_CODES = [
    (SEBoardConfigRefused, ExitCode.USAGE),
    (SEBoardModuleOff, ExitCode.USAGE),
]


class TestBoardErrors:
    def test_the_base_error_is_an_error_that_fails(self) -> None:
        assert issubclass(SEBoardError, SEError)
        assert SEBoardError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [item[0] for item in EXPECTED_CODES])
    def test_every_board_error_is_a_board_error(self, error_class: Type[SEBoardError]) -> None:
        assert issubclass(error_class, SEBoardError)

    @pytest.mark.parametrize(("error_class", "code"), EXPECTED_CODES)
    def test_every_board_error_has_its_exit_code(self, error_class: Type[SEBoardError], code: ExitCode) -> None:
        assert code == error_class.EXIT_CODE

    @pytest.mark.parametrize("error_class", [SEBoardError] + [item[0] for item in EXPECTED_CODES])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEBoardError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."
