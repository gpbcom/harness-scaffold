from __future__ import annotations

from typing import List, Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.qa.exception import SEQaError
from hscaffold.module.qa.verdict import exception
from hscaffold.module.qa.verdict.exception import (
    SEVerdictError,
    SEVerdictInputMissing,
    SEVerdictRestoreFailed,
    SEVerdictToolMissing,
    SEVerdictTriageInvalid,
    SEVerdictUnwritable,
)

LEAF_CLASSES = [
    SEVerdictInputMissing,
    SEVerdictRestoreFailed,
    SEVerdictToolMissing,
    SEVerdictTriageInvalid,
    SEVerdictUnwritable,
]


class TestVerdictErrors:
    @pytest.mark.parametrize("error_class", LEAF_CLASSES)
    def test_each_error_belongs_to_the_verdict_family(self, error_class: Type[SEVerdictError]) -> None:
        assert issubclass(error_class, SEVerdictError)

    def test_the_verdict_family_belongs_to_the_qa_family(self) -> None:
        assert issubclass(SEVerdictError, SEQaError)

    @pytest.mark.parametrize("error_class", [SEVerdictError, *LEAF_CLASSES])
    def test_each_class_exits_with_the_failure_code(self, error_class: Type[SEVerdictError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", LEAF_CLASSES)
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEVerdictError]) -> None:
        error = error_class("It failed.", "Fix it.")

        assert error.cause == "It failed."
        assert error.action == "Fix it."
        assert error.exit_code == ExitCode.FAILURE

    def test_the_package_exports_every_error_in_a_sorted_list(self) -> None:
        names: List[str] = list(exception.__all__)

        assert names == sorted(names)
        assert names == [
            "SEVerdictError",
            "SEVerdictInputMissing",
            "SEVerdictRestoreFailed",
            "SEVerdictToolMissing",
            "SEVerdictTriageInvalid",
            "SEVerdictUnwritable",
        ]
