from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.exception import SETicketError
from hscaffold.module.ticket.push.approval import exception as push_exceptions
from hscaffold.module.ticket.push.approval.exception import (
    SETicketPushAwaiting,
    SETicketPushError,
    SETicketPushRefused,
)


class TestTicketPushErrors:
    def test_the_base_is_a_ticket_error_that_fails(self) -> None:
        assert issubclass(SETicketPushError, SETicketError)
        assert SETicketPushError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [SETicketPushAwaiting, SETicketPushRefused])
    def test_each_error_is_a_push_error_that_fails(self, error_class: Type[SETicketPushError]) -> None:
        assert issubclass(error_class, SETicketPushError)
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [SETicketPushError, SETicketPushAwaiting, SETicketPushRefused])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SETicketPushError]) -> None:
        error = error_class("The cause.", "The action.")
        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_package_exports_its_errors_in_a_sorted_all(self) -> None:
        assert push_exceptions.__all__ == ["SETicketPushAwaiting", "SETicketPushError", "SETicketPushRefused"]
