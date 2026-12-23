from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.pack import exception as workflow_pack_exceptions
from hscaffold.engine.orchestrator.pack.exception import (
    SEWorkflowPackEngineExcluded,
    SEWorkflowPackError,
    SEWorkflowPackInvalid,
    SEWorkflowPackMissing,
    SEWorkflowPackStepKindUnknown,
    SEWorkflowPackStepUnperformed,
    SEWorkflowPackUnreadable,
)

SUBCLASSES: List[Type[SEWorkflowPackError]] = [
    SEWorkflowPackEngineExcluded,
    SEWorkflowPackInvalid,
    SEWorkflowPackMissing,
    SEWorkflowPackStepKindUnknown,
    SEWorkflowPackStepUnperformed,
    SEWorkflowPackUnreadable,
]
ALL_ERRORS: List[Type[SEWorkflowPackError]] = [SEWorkflowPackError, *SUBCLASSES]


class TestWorkflowPackErrors:
    def test_the_family_base_is_an_error(self) -> None:
        assert issubclass(SEWorkflowPackError, SEError)

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_each_error_belongs_to_the_family(self, error_class: Type[SEWorkflowPackError]) -> None:
        assert issubclass(error_class, SEWorkflowPackError)

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_each_error_exits_with_a_failure(self, error_class: Type[SEWorkflowPackError]) -> None:
        assert error_class("The cause.", "The action.").exit_code == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_the_cause_and_the_action_read_back(self, error_class: Type[SEWorkflowPackError]) -> None:
        error = error_class("The cause.", "The action.")
        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_package_exports_the_seven_errors(self) -> None:
        assert set(workflow_pack_exceptions.__all__) == {error_class.__name__ for error_class in ALL_ERRORS}
        assert len(workflow_pack_exceptions.__all__) == 7

    def test_the_exported_names_are_sorted(self) -> None:
        assert workflow_pack_exceptions.__all__ == sorted(workflow_pack_exceptions.__all__)
