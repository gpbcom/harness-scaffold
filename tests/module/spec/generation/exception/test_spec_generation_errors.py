from __future__ import annotations

from typing import List, Tuple, Type

import pytest

import hscaffold.module.spec.generation.exception as package
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.spec.exception import SESpecError
from hscaffold.module.spec.generation.exception import (
    SESpecGenerationAgentFailed,
    SESpecGenerationCheckFailed,
    SESpecGenerationError,
    SESpecGenerationLedgerUnreadable,
    SESpecGenerationLedgerUnwritable,
    SESpecGenerationPageRefused,
    SESpecGenerationRecordRefused,
    SESpecGenerationToolMissing,
)

ERRORS: List[Tuple[Type[SESpecGenerationError], ExitCode]] = [
    (SESpecGenerationAgentFailed, ExitCode.FAILURE),
    (SESpecGenerationCheckFailed, ExitCode.FAILURE),
    (SESpecGenerationError, ExitCode.FAILURE),
    (SESpecGenerationLedgerUnreadable, ExitCode.FAILURE),
    (SESpecGenerationLedgerUnwritable, ExitCode.FAILURE),
    (SESpecGenerationPageRefused, ExitCode.FAILURE),
    (SESpecGenerationRecordRefused, ExitCode.USAGE),
    (SESpecGenerationToolMissing, ExitCode.USAGE),
]


class TestSpecGenerationErrors:
    @pytest.mark.parametrize(("error", "code"), ERRORS)
    def test_each_error_is_a_spec_error(self, error: Type[SESpecGenerationError], code: ExitCode) -> None:
        assert issubclass(error, SESpecError)
        assert issubclass(error, SEError)

    @pytest.mark.parametrize(("error", "code"), ERRORS)
    def test_each_family_member_is_a_generation_error(self, error: Type[SESpecGenerationError], code: ExitCode) -> None:
        assert issubclass(error, SESpecGenerationError)

    @pytest.mark.parametrize(("error", "code"), ERRORS)
    def test_each_error_exits_with_its_code(self, error: Type[SESpecGenerationError], code: ExitCode) -> None:
        assert error.EXIT_CODE is code
        assert error("A cause.", "An action.").exit_code is code

    @pytest.mark.parametrize(("error", "code"), ERRORS)
    def test_each_error_keeps_its_cause_and_its_action(
        self, error: Type[SESpecGenerationError], code: ExitCode
    ) -> None:
        raised = error("The cause.", "The action.")
        assert raised.cause == "The cause."
        assert raised.action == "The action."
        assert raised.message == "The cause.\nThe action."

    @pytest.mark.parametrize(("error", "code"), ERRORS)
    def test_each_error_can_be_caught_as_the_family_base(
        self, error: Type[SESpecGenerationError], code: ExitCode
    ) -> None:
        with pytest.raises(SESpecGenerationError):
            raise error("The cause.", "The action.")

    @pytest.mark.parametrize(("error", "code"), ERRORS)
    def test_each_error_is_exported_by_the_package(self, error: Type[SESpecGenerationError], code: ExitCode) -> None:
        assert error.__name__ in package.__all__
        assert getattr(package, error.__name__) is error

    def test_the_exports_are_sorted(self) -> None:
        assert list(package.__all__) == sorted(package.__all__)
