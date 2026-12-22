from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.exception import SEBoardError
from hscaffold.module.board.issue import exception as issue_exception
from hscaffold.module.board.issue.exception import SEIssueError, SEIssueFilingFailed, SEIssueFilingUnavailable

ERRORS = [SEIssueFilingFailed, SEIssueFilingUnavailable]


class TestIssueErrors:
    def test_the_base_error_is_a_board_error_that_fails(self) -> None:
        assert issubclass(SEIssueError, SEBoardError)
        assert issubclass(SEIssueError, SEError)
        assert SEIssueError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", ERRORS)
    def test_every_issue_error_is_an_issue_error(self, error_class: Type[SEIssueError]) -> None:
        assert issubclass(error_class, SEIssueError)

    @pytest.mark.parametrize("error_class", [SEIssueError, *ERRORS])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEIssueError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_exports_are_sorted(self) -> None:
        assert issue_exception.__all__ == sorted(issue_exception.__all__)

    def test_every_error_is_exported(self) -> None:
        expected = {"SEIssueError"} | {item.__name__ for item in ERRORS}

        assert set(issue_exception.__all__) == expected
