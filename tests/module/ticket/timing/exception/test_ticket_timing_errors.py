from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.exception import SETicketError
from hscaffold.module.ticket.timing.exception import (
    SETicketTimingError,
    SETicketTimingReviewNoTicket,
    SETicketTimingReviewNotStarted,
    SETicketTimingReviewRunning,
    SETicketTimingUnreadable,
)


class TestTicketTimingErrors:
    def test_the_base_error_is_a_ticket_error_that_fails(self) -> None:
        assert issubclass(SETicketTimingError, SETicketError)
        assert SETicketTimingError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize(
        "error_class",
        [
            SETicketTimingReviewNoTicket,
            SETicketTimingReviewNotStarted,
            SETicketTimingReviewRunning,
            SETicketTimingUnreadable,
        ],
    )
    def test_every_timing_error_is_a_timing_error_that_fails(self, error_class: Type[SETicketTimingError]) -> None:
        assert issubclass(error_class, SETicketTimingError)
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    def test_an_unreadable_error_is_raised_with_a_cause_and_an_action(self) -> None:
        with pytest.raises(SETicketTimingError):
            raise SETicketTimingUnreadable("A row is cut.", "Fix the row.")

    @pytest.mark.parametrize(
        "error_class",
        [SETicketTimingReviewNoTicket, SETicketTimingReviewNotStarted, SETicketTimingReviewRunning],
    )
    def test_a_review_error_is_raised_with_a_message_and_an_action(
        self, error_class: Type[SETicketTimingError]
    ) -> None:
        with pytest.raises(error_class) as raised:
            raise error_class("The review is refused.", "Look at the ticket.")
        assert raised.value.cause == "The review is refused."
        assert raised.value.action == "Look at the ticket."
