from __future__ import annotations

from typing import List, Type

import pytest

import hscaffold.module.spec.freshness.exception as package
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.spec.exception import SESpecError
from hscaffold.module.spec.freshness.exception import SESpecFreshnessError, SESpecFreshnessOptionsInvalid

ERRORS: List[Type[SESpecFreshnessError]] = [SESpecFreshnessError, SESpecFreshnessOptionsInvalid]


class TestSpecFreshnessErrors:
    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_is_a_spec_error(self, error: Type[SESpecFreshnessError]) -> None:
        assert issubclass(error, SESpecError)
        assert issubclass(error, SEError)

    def test_invalid_options_are_a_freshness_error(self) -> None:
        assert issubclass(SESpecFreshnessOptionsInvalid, SESpecFreshnessError)

    @pytest.mark.parametrize(
        ("error", "code"),
        [(SESpecFreshnessError, ExitCode.FAILURE), (SESpecFreshnessOptionsInvalid, ExitCode.USAGE)],
    )
    def test_each_error_has_its_exit_code(self, error: Type[SESpecFreshnessError], code: ExitCode) -> None:
        assert error.EXIT_CODE is code
        assert error("A cause.", "An action.").exit_code is code

    @pytest.mark.parametrize("error", ERRORS)
    def test_each_error_keeps_its_cause_and_its_action(self, error: Type[SESpecFreshnessError]) -> None:
        raised = error("The cause.", "The action.")
        assert raised.cause == "The cause."
        assert raised.action == "The action."
        assert raised.message == "The cause.\nThe action."

    def test_the_package_exports_both_errors_sorted(self) -> None:
        assert package.__all__ == ["SESpecFreshnessError", "SESpecFreshnessOptionsInvalid"]
