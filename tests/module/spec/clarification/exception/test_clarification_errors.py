from __future__ import annotations

from typing import List, Type

import pytest

import hscaffold.module.spec.clarification.exception as package
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.spec.clarification.exception import SEClarificationEditRefused, SEClarificationError

ERRORS: List[Type[SEClarificationError]] = [SEClarificationEditRefused]


class TestClarificationErrors:
    def test_the_base_error_is_a_framework_error(self) -> None:
        assert issubclass(SEClarificationError, SEError)

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_is_a_clarification_error(self, error: Type[SEClarificationError]) -> None:
        assert issubclass(error, SEClarificationError)

    @pytest.mark.parametrize("error", [SEClarificationError, *ERRORS])
    def test_each_error_exits_with_the_failure_code(self, error: Type[SEClarificationError]) -> None:
        assert error.EXIT_CODE is ExitCode.FAILURE
        assert error("A cause.", "An action.").exit_code is ExitCode.FAILURE

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_can_be_caught_as_a_clarification_error(self, error: Type[SEClarificationError]) -> None:
        with pytest.raises(SEClarificationError):
            raise error("The cause.", "The action.")

    def test_the_package_exports_every_error_sorted(self) -> None:
        assert package.__all__ == sorted(package.__all__)
        assert set(package.__all__) == {"SEClarificationEditRefused", "SEClarificationError"}
