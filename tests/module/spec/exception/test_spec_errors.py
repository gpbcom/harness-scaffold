from __future__ import annotations

from typing import List, Type

import pytest

import hscaffold.module.spec.exception as package
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.spec.exception import (
    SESpecBaseUnreadable,
    SESpecCoverageUnreadable,
    SESpecDateInvalid,
    SESpecError,
    SESpecFactsInvalid,
    SESpecJournalMissing,
)

ERRORS: List[Type[SESpecError]] = [
    SESpecBaseUnreadable,
    SESpecCoverageUnreadable,
    SESpecDateInvalid,
    SESpecFactsInvalid,
    SESpecJournalMissing,
]


class TestSpecErrors:
    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_is_a_spec_error(self, error: Type[SESpecError]) -> None:
        assert issubclass(error, SESpecError)
        assert issubclass(error, SEError)

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_exits_with_the_usage_code(self, error: Type[SESpecError]) -> None:
        assert error.EXIT_CODE is ExitCode.USAGE
        assert error("A cause.", "An action.").exit_code is ExitCode.USAGE

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_keeps_its_cause_and_its_action(self, error: Type[SESpecError]) -> None:
        raised = error("The cause.", "The action.")
        assert raised.cause == "The cause."
        assert raised.action == "The action."
        assert raised.message == "The cause.\nThe action."

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_can_be_raised_and_caught_as_a_spec_error(self, error: Type[SESpecError]) -> None:
        with pytest.raises(SESpecError):
            raise error("The cause.", "The action.")

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_is_exported_by_the_package(self, error: Type[SESpecError]) -> None:
        assert error.__name__ in package.__all__
        assert getattr(package, error.__name__) is error
