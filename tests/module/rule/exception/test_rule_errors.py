from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.rule.exception import (
    SERuleDefinitionUnreadableError,
    SERuleEnforcerRunError,
    SERuleError,
)


class TestRuleErrors:
    @pytest.mark.parametrize("error_class", [SERuleDefinitionUnreadableError, SERuleEnforcerRunError])
    def test_the_new_errors_belong_to_the_rule_family(self, error_class: Type[SERuleError]) -> None:
        assert issubclass(error_class, SERuleError)

    @pytest.mark.parametrize("error_class", [SERuleDefinitionUnreadableError, SERuleEnforcerRunError])
    def test_the_new_errors_exit_with_the_failure_code(self, error_class: Type[SERuleError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", [SERuleDefinitionUnreadableError, SERuleEnforcerRunError])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SERuleError]) -> None:
        error = error_class("It failed.", "Fix it.")

        assert error.cause == "It failed."
        assert error.action == "Fix it."
