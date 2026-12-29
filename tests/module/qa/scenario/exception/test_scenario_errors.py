from __future__ import annotations

from typing import List, Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.qa.exception import SEQaError
from hscaffold.module.qa.scenario import exception
from hscaffold.module.qa.scenario.exception import (
    SEScenarioAnswerInvalid,
    SEScenarioCompileFailed,
    SEScenarioError,
    SEScenarioPersonaMissing,
    SEScenarioRefused,
    SEScenarioSpecUnreadable,
    SEScenarioTicketUnreadable,
    SEScenarioToolMissing,
    SEScenarioUnwritable,
)

LEAF_CLASSES = [
    SEScenarioAnswerInvalid,
    SEScenarioCompileFailed,
    SEScenarioPersonaMissing,
    SEScenarioRefused,
    SEScenarioSpecUnreadable,
    SEScenarioTicketUnreadable,
    SEScenarioToolMissing,
    SEScenarioUnwritable,
]


class TestScenarioErrors:
    @pytest.mark.parametrize("error_class", LEAF_CLASSES)
    def test_each_error_belongs_to_the_scenario_family(self, error_class: Type[SEScenarioError]) -> None:
        assert issubclass(error_class, SEScenarioError)

    def test_the_scenario_family_belongs_to_the_qa_family(self) -> None:
        assert issubclass(SEScenarioError, SEQaError)

    @pytest.mark.parametrize("error_class", [SEScenarioError, *LEAF_CLASSES])
    def test_each_class_exits_with_the_failure_code(self, error_class: Type[SEScenarioError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", LEAF_CLASSES)
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEScenarioError]) -> None:
        error = error_class("It failed.", "Fix it.")

        assert error.cause == "It failed."
        assert error.action == "Fix it."
        assert error.exit_code == ExitCode.FAILURE

    def test_the_package_exports_every_error_in_a_sorted_list(self) -> None:
        names: List[str] = list(exception.__all__)

        assert names == sorted(names)
        assert names == [
            "SEScenarioAnswerInvalid",
            "SEScenarioCompileFailed",
            "SEScenarioError",
            "SEScenarioPersonaMissing",
            "SEScenarioRefused",
            "SEScenarioSpecUnreadable",
            "SEScenarioTicketUnreadable",
            "SEScenarioToolMissing",
            "SEScenarioUnwritable",
        ]
