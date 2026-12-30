from __future__ import annotations

from typing import Type

import pytest

import hscaffold.module.ticket.progress.exception as progress_exception
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.exception import SETicketError
from hscaffold.module.ticket.progress.exception import SETicketProgressError, SETicketProgressNoJournal


class TestTicketProgressErrors:
    def test_the_base_error_is_a_ticket_error_that_fails(self) -> None:
        assert issubclass(SETicketProgressError, SETicketError)
        assert SETicketProgressError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [SETicketProgressNoJournal])
    def test_every_progress_error_is_a_progress_error_that_fails(
        self, error_class: Type[SETicketProgressError]
    ) -> None:
        assert issubclass(error_class, SETicketProgressError)
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    def test_a_missing_journal_error_is_raised_with_a_cause_and_an_action(self) -> None:
        with pytest.raises(SETicketProgressError) as raised:
            raise SETicketProgressNoJournal("T1.01 has no journal.", "Run the ticket first.")
        assert raised.value.cause == "T1.01 has no journal."
        assert raised.value.action == "Run the ticket first."

    def test_the_package_exports_its_errors_sorted(self) -> None:
        assert progress_exception.__all__ == ["SETicketProgressError", "SETicketProgressNoJournal"]
