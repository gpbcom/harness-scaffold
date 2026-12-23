from __future__ import annotations

from typing import ClassVar, List, Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.approval import exception
from hscaffold.module.ticket.approval.exception import (
    SEApprovalByAgent,
    SEApprovalCredentialMissing,
    SEApprovalError,
    SEApprovalNotInTeam,
    SEApprovalNotNamed,
    SEApprovalUnreadable,
    SEApprovalUnwritable,
)


class TestApprovalErrors:
    SUBCLASSES: ClassVar[List[Type[SEApprovalError]]] = [
        SEApprovalByAgent,
        SEApprovalCredentialMissing,
        SEApprovalNotInTeam,
        SEApprovalNotNamed,
        SEApprovalUnreadable,
        SEApprovalUnwritable,
    ]

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_each_error_belongs_to_the_approval_family(self, error_class: Type[SEApprovalError]) -> None:
        assert issubclass(error_class, SEApprovalError)

    def test_the_approval_family_is_an_engine_error(self) -> None:
        assert issubclass(SEApprovalError, SEError)

    @pytest.mark.parametrize("error_class", [SEApprovalError, *SUBCLASSES])
    def test_each_class_exits_with_the_failure_code(self, error_class: Type[SEApprovalError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEApprovalError]) -> None:
        error = error_class("It failed.", "Fix it.")

        assert error.cause == "It failed."
        assert error.action == "Fix it."
        assert error.exit_code == ExitCode.FAILURE

    def test_the_package_exports_every_error_in_a_sorted_list(self) -> None:
        names: List[str] = list(exception.__all__)

        assert names == sorted(names)
        family: List[Type[SEApprovalError]] = [SEApprovalError, *self.SUBCLASSES]
        assert set(names) == {error_class.__name__ for error_class in family}
