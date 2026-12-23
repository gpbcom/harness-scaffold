from __future__ import annotations

from typing import List, Type

import pytest

import hscaffold.module.spec.duplicate.exception as package
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.spec.duplicate.exception import SEDuplicateAgentFailed, SEDuplicateError

ERRORS: List[Type[SEDuplicateError]] = [SEDuplicateError, SEDuplicateAgentFailed]


class TestDuplicateErrors:
    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_is_an_engine_error(self, error: Type[SEDuplicateError]) -> None:
        assert issubclass(error, SEDuplicateError)
        assert issubclass(error, SEError)

    def test_the_agent_failure_is_a_duplicate_error(self) -> None:
        assert issubclass(SEDuplicateAgentFailed, SEDuplicateError)
        assert SEDuplicateAgentFailed is not SEDuplicateError

    def test_the_family_base_is_an_engine_error(self) -> None:
        assert SEDuplicateError.__bases__ == (SEError,)

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_exits_with_the_failure_code(self, error: Type[SEDuplicateError]) -> None:
        assert error.EXIT_CODE is ExitCode.FAILURE
        assert error("A cause.", "An action.").exit_code is ExitCode.FAILURE

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_keeps_its_cause_and_its_action(self, error: Type[SEDuplicateError]) -> None:
        raised = error("The cause.", "The action.")
        assert raised.cause == "The cause."
        assert raised.action == "The action."
        assert raised.message == "The cause.\nThe action."

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_can_be_raised_and_caught_as_a_duplicate_error(self, error: Type[SEDuplicateError]) -> None:
        with pytest.raises(SEDuplicateError):
            raise error("The cause.", "The action.")

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_is_exported_by_the_package(self, error: Type[SEDuplicateError]) -> None:
        assert error.__name__ in package.__all__
        assert getattr(package, error.__name__) is error

    def test_the_exports_are_sorted(self) -> None:
        assert list(package.__all__) == sorted(package.__all__)
