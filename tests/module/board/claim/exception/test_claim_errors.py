from __future__ import annotations

from typing import Type

import pytest

import hscaffold.module.board.claim.exception as exception_package
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.claim.exception import (
    SEClaimAccountMissing,
    SEClaimAccountUnverified,
    SEClaimError,
    SEClaimFileInvalid,
    SEClaimFileUnwritable,
    SEClaimItemMissing,
    SEClaimNoAssignee,
    SEClaimNotHolder,
    SEClaimPersonUnknown,
    SEClaimRaced,
    SEClaimTakeOverRefused,
    SEClaimTeamMissing,
    SEClaimTicketDone,
    SEClaimToolUnreachable,
)
from hscaffold.module.board.exception import SEBoardError

MEMBERS = [
    SEClaimAccountMissing,
    SEClaimAccountUnverified,
    SEClaimFileInvalid,
    SEClaimFileUnwritable,
    SEClaimItemMissing,
    SEClaimNoAssignee,
    SEClaimNotHolder,
    SEClaimPersonUnknown,
    SEClaimRaced,
    SEClaimTakeOverRefused,
    SEClaimTeamMissing,
    SEClaimTicketDone,
    SEClaimToolUnreachable,
]
FAMILY = [SEClaimError, *MEMBERS]


class TestClaimErrors:
    def test_the_base_error_is_a_board_error(self) -> None:
        assert issubclass(SEClaimError, SEBoardError)

    @pytest.mark.parametrize("error_class", MEMBERS)
    def test_every_claim_error_is_a_claim_error(self, error_class: Type[SEClaimError]) -> None:
        assert issubclass(error_class, SEClaimError)

    @pytest.mark.parametrize("error_class", FAMILY)
    def test_every_claim_error_fails_with_the_failure_exit_code(self, error_class: Type[SEClaimError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", FAMILY)
    def test_every_claim_error_is_importable_from_the_package(self, error_class: Type[SEClaimError]) -> None:
        assert getattr(exception_package, error_class.__name__) is error_class

    @pytest.mark.parametrize("error_class", FAMILY)
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEClaimError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_package_exports_every_error_sorted(self) -> None:
        assert exception_package.__all__ == sorted(error_class.__name__ for error_class in FAMILY)
        assert len(exception_package.__all__) == 14
