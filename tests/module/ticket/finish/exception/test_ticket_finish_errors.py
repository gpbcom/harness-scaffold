from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.exception import SETicketError
from hscaffold.module.ticket.finish import exception as finish_exception
from hscaffold.module.ticket.finish.exception import (
    SETicketFinishBranchRefused,
    SETicketFinishCheckFailed,
    SETicketFinishConflict,
    SETicketFinishError,
    SETicketFinishNoChange,
    SETicketFinishPullRequestFailed,
    SETicketFinishPushFailed,
    SETicketFinishRegenerationFailed,
)

FINISH_ERRORS = [
    SETicketFinishBranchRefused,
    SETicketFinishCheckFailed,
    SETicketFinishConflict,
    SETicketFinishNoChange,
    SETicketFinishPullRequestFailed,
    SETicketFinishPushFailed,
    SETicketFinishRegenerationFailed,
]


class TestTicketFinishErrors:
    def test_the_base_error_is_a_ticket_error_that_fails(self) -> None:
        assert issubclass(SETicketFinishError, SETicketError)
        assert SETicketFinishError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", FINISH_ERRORS)
    def test_every_finish_error_is_a_finish_error(self, error_class: Type[SETicketFinishError]) -> None:
        assert issubclass(error_class, SETicketFinishError)

    @pytest.mark.parametrize("error_class", FINISH_ERRORS)
    def test_every_finish_error_exits_with_failure(self, error_class: Type[SETicketFinishError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [SETicketFinishError, *FINISH_ERRORS])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SETicketFinishError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_package_lists_exactly_the_eight_names_sorted(self) -> None:
        assert finish_exception.__all__ == sorted(finish_exception.__all__)
        assert set(finish_exception.__all__) == {
            "SETicketFinishBranchRefused",
            "SETicketFinishCheckFailed",
            "SETicketFinishConflict",
            "SETicketFinishError",
            "SETicketFinishNoChange",
            "SETicketFinishPullRequestFailed",
            "SETicketFinishPushFailed",
            "SETicketFinishRegenerationFailed",
        }
        assert len(finish_exception.__all__) == 8
