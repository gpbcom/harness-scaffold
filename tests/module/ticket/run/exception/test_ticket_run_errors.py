from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.exception import SETicketError
from hscaffold.module.ticket.run import exception as run_exception
from hscaffold.module.ticket.run.exception import (
    SETicketRunConflictUnresolved,
    SETicketRunDocumentClaimed,
    SETicketRunDoneFailed,
    SETicketRunError,
    SETicketRunPathMissing,
    SETicketRunTaskFailed,
)

RUN_ERRORS = [
    SETicketRunConflictUnresolved,
    SETicketRunDocumentClaimed,
    SETicketRunDoneFailed,
    SETicketRunPathMissing,
    SETicketRunTaskFailed,
]
CLAIM_ERRORS = ["SETicketRunPlanChangeNeeded", "SETicketRunRebuildNeeded"]


class TestTicketRunErrors:
    def test_the_base_error_is_a_ticket_error_that_fails(self) -> None:
        assert issubclass(SETicketRunError, SETicketError)
        assert SETicketRunError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", RUN_ERRORS)
    def test_every_run_error_is_a_run_error_and_a_ticket_error(self, error_class: Type[SETicketRunError]) -> None:
        assert issubclass(error_class, SETicketRunError)
        assert issubclass(error_class, SETicketError)

    @pytest.mark.parametrize("error_class", RUN_ERRORS)
    def test_every_run_error_exits_with_failure(self, error_class: Type[SETicketRunError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [SETicketRunError, *RUN_ERRORS])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SETicketRunError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."

    @pytest.mark.parametrize("name", CLAIM_ERRORS)
    def test_a_claim_error_is_a_run_error_that_exits_with_failure(self, name: str) -> None:
        error_class = getattr(run_exception, name)

        assert issubclass(error_class, SETicketRunError)
        assert issubclass(error_class, SETicketError)
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("name", CLAIM_ERRORS)
    def test_a_claim_error_keeps_its_cause_and_its_action(self, name: str) -> None:
        error = getattr(run_exception, name)("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_package_lists_exactly_the_eight_names_sorted(self) -> None:
        assert run_exception.__all__ == sorted(run_exception.__all__)
        assert set(run_exception.__all__) == {
            "SETicketRunConflictUnresolved",
            "SETicketRunDocumentClaimed",
            "SETicketRunDoneFailed",
            "SETicketRunError",
            "SETicketRunPathMissing",
            "SETicketRunPlanChangeNeeded",
            "SETicketRunRebuildNeeded",
            "SETicketRunTaskFailed",
        }
        assert len(run_exception.__all__) == 8
