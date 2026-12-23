from __future__ import annotations

from typing import List, Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.qa.exception import SEQaError
from hscaffold.module.qa.report import exception
from hscaffold.module.qa.report.exception import (
    SEReportError,
    SEReportUnwritable,
    SEReportVerdictUnreadable,
)

LEAF_CLASSES = [
    SEReportUnwritable,
    SEReportVerdictUnreadable,
]


class TestReportErrors:
    @pytest.mark.parametrize("error_class", LEAF_CLASSES)
    def test_each_error_belongs_to_the_report_family(self, error_class: Type[SEReportError]) -> None:
        assert issubclass(error_class, SEReportError)

    def test_the_report_family_belongs_to_the_qa_family(self) -> None:
        assert issubclass(SEReportError, SEQaError)

    @pytest.mark.parametrize("error_class", [SEReportError, *LEAF_CLASSES])
    def test_each_class_exits_with_the_failure_code(self, error_class: Type[SEReportError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", LEAF_CLASSES)
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEReportError]) -> None:
        error = error_class("It failed.", "Fix it.")

        assert error.cause == "It failed."
        assert error.action == "Fix it."
        assert error.exit_code == ExitCode.FAILURE

    def test_the_package_exports_every_error_in_a_sorted_list(self) -> None:
        names: List[str] = list(exception.__all__)

        assert names == sorted(names)
        assert names == [
            "SEReportError",
            "SEReportUnwritable",
            "SEReportVerdictUnreadable",
        ]
