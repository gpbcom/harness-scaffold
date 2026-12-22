from __future__ import annotations

from typing import Dict, Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.rule.efficiency.exception import (
    SEEfficiencyAnalystFailedError,
    SEEfficiencyError,
    SEEfficiencyPhaseInvalidError,
    SEEfficiencyPhaseNotDoneError,
    SEEfficiencyPhaseUnknownError,
    SEEfficiencyReportMissingError,
)
from hscaffold.module.rule.exception import SERuleError


class TestEfficiencyErrors:
    EXIT_CODES: Dict[Type[SEEfficiencyError], ExitCode] = {
        SEEfficiencyError: ExitCode.FAILURE,
        SEEfficiencyAnalystFailedError: ExitCode.FAILURE,
        SEEfficiencyPhaseInvalidError: ExitCode.USAGE,
        SEEfficiencyPhaseNotDoneError: ExitCode.FAILURE,
        SEEfficiencyPhaseUnknownError: ExitCode.USAGE,
        SEEfficiencyReportMissingError: ExitCode.FAILURE,
    }

    def test_the_family_base_belongs_to_the_rule_family(self) -> None:
        assert issubclass(SEEfficiencyError, SERuleError)

    @pytest.mark.parametrize("error_class", list(EXIT_CODES))
    def test_every_error_belongs_to_the_efficiency_family(self, error_class: Type[SEEfficiencyError]) -> None:
        assert issubclass(error_class, SEEfficiencyError)

    @pytest.mark.parametrize("error_class", [item for item in EXIT_CODES if item is not SEEfficiencyError])
    def test_every_error_but_the_base_is_a_subclass_of_it(self, error_class: Type[SEEfficiencyError]) -> None:
        assert error_class.__mro__[1] is SEEfficiencyError

    @pytest.mark.parametrize(("error_class", "code"), list(EXIT_CODES.items()))
    def test_every_error_exits_with_its_code(self, error_class: Type[SEEfficiencyError], code: ExitCode) -> None:
        assert code == error_class.EXIT_CODE

    @pytest.mark.parametrize("error_class", list(EXIT_CODES))
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEEfficiencyError]) -> None:
        error = error_class("It failed.", "Fix it.")

        assert error.cause == "It failed."
        assert error.action == "Fix it."
