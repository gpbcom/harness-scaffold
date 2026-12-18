from __future__ import annotations

from typing import List, Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.qa import exception
from hscaffold.module.qa.exception import SEQaContractInvalid, SEQaContractUnreadable, SEQaError


class TestQaErrors:
    @pytest.mark.parametrize("error_class", [SEQaContractInvalid, SEQaContractUnreadable])
    def test_a_contract_error_belongs_to_the_qa_family(self, error_class: Type[SEQaError]) -> None:
        assert issubclass(error_class, SEQaError)

    def test_the_qa_family_is_an_engine_error(self) -> None:
        assert issubclass(SEQaError, SEError)

    @pytest.mark.parametrize("error_class", [SEQaError, SEQaContractInvalid, SEQaContractUnreadable])
    def test_each_class_exits_with_the_failure_code(self, error_class: Type[SEQaError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [SEQaContractInvalid, SEQaContractUnreadable])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEQaError]) -> None:
        error = error_class("It failed.", "Fix it.")

        assert error.cause == "It failed."
        assert error.action == "Fix it."
        assert error.exit_code == ExitCode.FAILURE

    def test_the_package_exports_every_error_in_a_sorted_list(self) -> None:
        names: List[str] = list(exception.__all__)

        assert names == sorted(names)
        assert names == ["SEQaContractInvalid", "SEQaContractUnreadable", "SEQaError"]
