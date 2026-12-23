from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.exception import SETicketError
from hscaffold.module.ticket.verdict import exception as verdict_exception
from hscaffold.module.ticket.verdict.exception import (
    SEVerdictError,
    SEVerdictFileMissing,
    SEVerdictFileUnreadable,
    SEVerdictPageInvalid,
)

VERDICT_ERRORS = [SEVerdictFileMissing, SEVerdictFileUnreadable, SEVerdictPageInvalid]


class TestVerdictErrors:
    def test_the_base_error_is_a_ticket_error_that_fails(self) -> None:
        assert issubclass(SEVerdictError, SETicketError)
        assert SEVerdictError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", VERDICT_ERRORS)
    def test_every_verdict_error_is_a_verdict_error(self, error_class: Type[SEVerdictError]) -> None:
        assert issubclass(error_class, SEVerdictError)

    @pytest.mark.parametrize("error_class", VERDICT_ERRORS)
    def test_every_verdict_error_exits_with_failure(self, error_class: Type[SEVerdictError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [SEVerdictError, *VERDICT_ERRORS])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEVerdictError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_package_lists_exactly_the_four_names_sorted(self) -> None:
        assert verdict_exception.__all__ == sorted(verdict_exception.__all__)
        assert set(verdict_exception.__all__) == {
            "SEVerdictError",
            "SEVerdictFileMissing",
            "SEVerdictFileUnreadable",
            "SEVerdictPageInvalid",
        }
        assert len(verdict_exception.__all__) == 4
