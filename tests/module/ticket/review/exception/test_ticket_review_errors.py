from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.exception import SETicketError
from hscaffold.module.ticket.review import exception as review_exception
from hscaffold.module.ticket.review.exception import (
    SETicketReviewBlocked,
    SETicketReviewError,
    SETicketReviewFixFailed,
    SETicketReviewNoVerdict,
)

REVIEW_ERRORS = [
    SETicketReviewBlocked,
    SETicketReviewFixFailed,
    SETicketReviewNoVerdict,
]


class TestTicketReviewErrors:
    def test_the_base_error_is_a_ticket_error_that_fails(self) -> None:
        assert issubclass(SETicketReviewError, SETicketError)
        assert SETicketReviewError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", REVIEW_ERRORS)
    def test_every_review_error_is_a_review_error(self, error_class: Type[SETicketReviewError]) -> None:
        assert issubclass(error_class, SETicketReviewError)

    @pytest.mark.parametrize("error_class", REVIEW_ERRORS)
    def test_every_review_error_exits_with_failure(self, error_class: Type[SETicketReviewError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [SETicketReviewError, *REVIEW_ERRORS])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SETicketReviewError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_package_lists_exactly_the_four_names_sorted(self) -> None:
        assert review_exception.__all__ == sorted(review_exception.__all__)
        assert set(review_exception.__all__) == {
            "SETicketReviewBlocked",
            "SETicketReviewError",
            "SETicketReviewFixFailed",
            "SETicketReviewNoVerdict",
        }
        assert len(review_exception.__all__) == 4
