from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.assignee import exception
from hscaffold.module.ticket.assignee.exception import (
    SETicketAssigneeDeclined,
    SETicketAssigneeError,
    SETicketAssigneeHeld,
    SETicketAssigneePageMissing,
    SETicketAssigneeUnattended,
    SETicketAssigneeUnverified,
)
from hscaffold.module.ticket.exception import SETicketError

ERROR_CLASSES = [
    SETicketAssigneeDeclined,
    SETicketAssigneeHeld,
    SETicketAssigneePageMissing,
    SETicketAssigneeUnattended,
    SETicketAssigneeUnverified,
]


class TestTicketAssigneeErrors:
    def test_the_base_error_is_a_ticket_error_that_fails(self) -> None:
        assert issubclass(SETicketAssigneeError, SETicketError)
        assert SETicketAssigneeError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", ERROR_CLASSES)
    def test_every_assignee_error_is_an_assignee_error_that_fails(
        self, error_class: Type[SETicketAssigneeError]
    ) -> None:
        assert issubclass(error_class, SETicketAssigneeError)
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [SETicketAssigneeError, *ERROR_CLASSES])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SETicketAssigneeError]) -> None:
        with pytest.raises(error_class) as raised:
            raise error_class("The cause.", "The action.")

        assert raised.value.cause == "The cause."
        assert raised.value.action == "The action."

    def test_the_package_exports_every_error_in_a_sorted_list(self) -> None:
        assert exception.__all__ == sorted(exception.__all__)
        assert {item.__name__ for item in [SETicketAssigneeError, *ERROR_CLASSES]} <= set(exception.__all__)
