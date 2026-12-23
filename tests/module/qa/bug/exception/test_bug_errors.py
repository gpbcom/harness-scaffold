from __future__ import annotations

from typing import List, Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.qa.bug import exception
from hscaffold.module.qa.bug.exception import (
    SEBugError,
    SEBugFingerprintUnfiled,
    SEBugLedgerUnreadable,
    SEBugLedgerUnwritable,
    SEBugSinkRefused,
    SEBugSinkUnwritable,
    SEBugToolUnauthorized,
    SEBugToolUnreachable,
)
from hscaffold.module.qa.exception import SEQaError

LEAF_CLASSES = [
    SEBugFingerprintUnfiled,
    SEBugLedgerUnreadable,
    SEBugLedgerUnwritable,
    SEBugSinkRefused,
    SEBugSinkUnwritable,
    SEBugToolUnauthorized,
    SEBugToolUnreachable,
]


class TestBugErrors:
    @pytest.mark.parametrize("error_class", LEAF_CLASSES)
    def test_each_error_belongs_to_the_bug_family(self, error_class: Type[SEBugError]) -> None:
        assert issubclass(error_class, SEBugError)

    def test_the_bug_family_belongs_to_the_qa_family(self) -> None:
        assert issubclass(SEBugError, SEQaError)

    @pytest.mark.parametrize("error_class", [SEBugError, *LEAF_CLASSES])
    def test_each_class_exits_with_the_failure_code(self, error_class: Type[SEBugError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", LEAF_CLASSES)
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEBugError]) -> None:
        error = error_class("It failed.", "Fix it.")

        assert error.cause == "It failed."
        assert error.action == "Fix it."
        assert error.exit_code == ExitCode.FAILURE

    def test_the_package_exports_every_error_in_a_sorted_list(self) -> None:
        names: List[str] = list(exception.__all__)

        assert names == sorted(names)
        assert names == [
            "SEBugError",
            "SEBugFingerprintUnfiled",
            "SEBugLedgerUnreadable",
            "SEBugLedgerUnwritable",
            "SEBugSinkRefused",
            "SEBugSinkUnwritable",
            "SEBugToolUnauthorized",
            "SEBugToolUnreachable",
        ]
