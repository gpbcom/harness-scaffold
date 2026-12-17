from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.exception import (
    SETicketAgentAnswerInvalid,
    SETicketCheckFailed,
    SETicketConfigRefused,
    SETicketError,
    SETicketIdInvalid,
    SETicketItemUnknown,
    SETicketModuleOff,
    SETicketPlaceholderMissing,
    SETicketPlanApproved,
    SETicketPlanInvalid,
    SETicketPlanMissing,
    SETicketPlanNotApproved,
    SETicketPlanStale,
    SETicketPlanUnreadable,
    SETicketRoadmapUnreadable,
    SETicketToolMissing,
    SETicketUnknown,
    SETicketUnspecified,
)

EXPECTED_CODES = [
    (SETicketAgentAnswerInvalid, ExitCode.FAILURE),
    (SETicketCheckFailed, ExitCode.FAILURE),
    (SETicketConfigRefused, ExitCode.USAGE),
    (SETicketIdInvalid, ExitCode.USAGE),
    (SETicketItemUnknown, ExitCode.FAILURE),
    (SETicketModuleOff, ExitCode.USAGE),
    (SETicketPlaceholderMissing, ExitCode.FAILURE),
    (SETicketPlanApproved, ExitCode.FAILURE),
    (SETicketPlanInvalid, ExitCode.FAILURE),
    (SETicketPlanMissing, ExitCode.FAILURE),
    (SETicketPlanNotApproved, ExitCode.FAILURE),
    (SETicketPlanStale, ExitCode.FAILURE),
    (SETicketPlanUnreadable, ExitCode.FAILURE),
    (SETicketRoadmapUnreadable, ExitCode.FAILURE),
    (SETicketToolMissing, ExitCode.USAGE),
    (SETicketUnknown, ExitCode.USAGE),
    (SETicketUnspecified, ExitCode.FAILURE),
]


class TestTicketErrors:
    def test_the_base_error_is_an_error_that_fails(self) -> None:
        assert issubclass(SETicketError, SEError)
        assert SETicketError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [item[0] for item in EXPECTED_CODES])
    def test_every_ticket_error_is_a_ticket_error(self, error_class: Type[SETicketError]) -> None:
        assert issubclass(error_class, SETicketError)

    @pytest.mark.parametrize(("error_class", "code"), EXPECTED_CODES)
    def test_every_ticket_error_has_its_exit_code(self, error_class: Type[SETicketError], code: ExitCode) -> None:
        assert code == error_class.EXIT_CODE

    @pytest.mark.parametrize("error_class", [SETicketError] + [item[0] for item in EXPECTED_CODES])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SETicketError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."
