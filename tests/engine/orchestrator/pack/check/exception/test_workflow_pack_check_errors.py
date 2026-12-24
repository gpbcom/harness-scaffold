from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.pack.check import exception as workflow_pack_check_exceptions
from hscaffold.engine.orchestrator.pack.check.exception import (
    SEWorkflowPackCheckError,
    SEWorkflowPackCheckHeadlessMissing,
    SEWorkflowPackCheckNotNeutral,
)
from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackError

SUBCLASSES: List[Type[SEWorkflowPackCheckError]] = [
    SEWorkflowPackCheckHeadlessMissing,
    SEWorkflowPackCheckNotNeutral,
]
ALL_ERRORS: List[Type[SEWorkflowPackCheckError]] = [SEWorkflowPackCheckError, *SUBCLASSES]


class TestWorkflowPackCheckErrors:
    def test_the_family_base_is_a_workflow_pack_error(self) -> None:
        assert issubclass(SEWorkflowPackCheckError, SEWorkflowPackError)
        assert issubclass(SEWorkflowPackCheckError, SEError)

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_each_error_belongs_to_the_family(self, error_class: Type[SEWorkflowPackCheckError]) -> None:
        assert issubclass(error_class, SEWorkflowPackCheckError)

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_each_error_exits_with_a_failure(self, error_class: Type[SEWorkflowPackCheckError]) -> None:
        assert error_class("The cause.", "The action.").exit_code == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_the_cause_and_the_action_read_back(self, error_class: Type[SEWorkflowPackCheckError]) -> None:
        error = error_class("The cause.", "The action.")
        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_package_exports_the_three_errors(self) -> None:
        assert set(workflow_pack_check_exceptions.__all__) == {error_class.__name__ for error_class in ALL_ERRORS}
        assert len(workflow_pack_check_exceptions.__all__) == 3

    def test_the_exported_names_are_sorted(self) -> None:
        assert workflow_pack_check_exceptions.__all__ == sorted(workflow_pack_check_exceptions.__all__)
