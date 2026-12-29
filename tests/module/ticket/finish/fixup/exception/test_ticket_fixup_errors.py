from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.finish.exception import SETicketFinishError
from hscaffold.module.ticket.finish.fixup import exception as fixup_exception
from hscaffold.module.ticket.finish.fixup.exception import (
    SETicketFixupCheckFailed,
    SETicketFixupConflict,
    SETicketFixupError,
    SETicketFixupNotFinished,
    SETicketFixupPathHeld,
    SETicketFixupPathUnchanged,
    SETicketFixupRefused,
    SETicketFixupRemoteMoved,
    SETicketFixupSubjectEmpty,
)

FIXUP_ERRORS = [
    SETicketFixupCheckFailed,
    SETicketFixupConflict,
    SETicketFixupNotFinished,
    SETicketFixupPathHeld,
    SETicketFixupPathUnchanged,
    SETicketFixupRefused,
    SETicketFixupRemoteMoved,
    SETicketFixupSubjectEmpty,
]


class TestTicketFixupErrors:
    def test_the_base_error_is_a_finish_error(self) -> None:
        assert issubclass(SETicketFixupError, SETicketFinishError)

    @pytest.mark.parametrize("error_class", FIXUP_ERRORS)
    def test_every_fixup_error_is_a_fixup_error(self, error_class: Type[SETicketFixupError]) -> None:
        assert issubclass(error_class, SETicketFixupError)

    @pytest.mark.parametrize("error_class", [SETicketFixupError, *FIXUP_ERRORS])
    def test_every_fixup_error_exits_with_failure(self, error_class: Type[SETicketFixupError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [SETicketFixupError, *FIXUP_ERRORS])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SETicketFixupError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_package_lists_exactly_the_nine_names_sorted(self) -> None:
        assert fixup_exception.__all__ == sorted(fixup_exception.__all__)
        assert set(fixup_exception.__all__) == {
            "SETicketFixupCheckFailed",
            "SETicketFixupConflict",
            "SETicketFixupError",
            "SETicketFixupNotFinished",
            "SETicketFixupPathHeld",
            "SETicketFixupPathUnchanged",
            "SETicketFixupRefused",
            "SETicketFixupRemoteMoved",
            "SETicketFixupSubjectEmpty",
        }
        assert len(fixup_exception.__all__) == 9
