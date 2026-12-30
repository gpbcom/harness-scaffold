from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.exception import SETicketError
from hscaffold.module.ticket.explanation import exception as explanation_exception
from hscaffold.module.ticket.explanation.exception import (
    SETicketExplanationError,
    SETicketExplanationLinkBroken,
    SETicketExplanationNoAnswer,
)

EXPLANATION_ERRORS = [
    SETicketExplanationLinkBroken,
    SETicketExplanationNoAnswer,
]


class TestTicketExplanationErrors:
    def test_the_base_error_is_a_ticket_error_that_fails(self) -> None:
        assert issubclass(SETicketExplanationError, SETicketError)
        assert SETicketExplanationError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", EXPLANATION_ERRORS)
    def test_every_explanation_error_is_an_explanation_error(self, error_class: Type[SETicketExplanationError]) -> None:
        assert issubclass(error_class, SETicketExplanationError)

    @pytest.mark.parametrize("error_class", EXPLANATION_ERRORS)
    def test_every_explanation_error_exits_with_failure(self, error_class: Type[SETicketExplanationError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [SETicketExplanationError, *EXPLANATION_ERRORS])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SETicketExplanationError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_package_lists_exactly_the_three_names_sorted(self) -> None:
        assert explanation_exception.__all__ == sorted(explanation_exception.__all__)
        assert set(explanation_exception.__all__) == {
            "SETicketExplanationError",
            "SETicketExplanationLinkBroken",
            "SETicketExplanationNoAnswer",
        }
        assert len(explanation_exception.__all__) == 3
