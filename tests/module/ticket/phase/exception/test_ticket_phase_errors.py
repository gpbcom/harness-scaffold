from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.exception import SETicketError
from hscaffold.module.ticket.phase.exception import (
    SETicketPhaseError,
    SETicketPhaseGraphFailed,
    SETicketPhaseNotDone,
    SETicketPhasePublishFailed,
)

SUBCLASSES = [SETicketPhaseGraphFailed, SETicketPhaseNotDone, SETicketPhasePublishFailed]


class TestTicketPhaseErrors:
    def test_the_family_base_is_a_ticket_error_that_fails(self) -> None:
        assert issubclass(SETicketPhaseError, SETicketError)
        assert SETicketPhaseError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_every_phase_error_is_a_phase_error(self, error_class: Type[SETicketPhaseError]) -> None:
        assert issubclass(error_class, SETicketPhaseError)

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_every_phase_error_has_its_exit_code(self, error_class: Type[SETicketPhaseError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [SETicketPhaseError, *SUBCLASSES])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SETicketPhaseError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."
