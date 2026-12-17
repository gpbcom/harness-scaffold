from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.run.graph import exception as orchestrator_exceptions
from hscaffold.engine.orchestrator.run.graph.exception import (
    SEGraphAgentUnknown,
    SEGraphCycle,
    SEGraphDependencyUnknown,
    SEGraphEmpty,
    SEGraphError,
    SEGraphFileShared,
    SEGraphTaskDuplicated,
    SEGraphTestsMissing,
)

SUBCLASSES: List[Type[SEGraphError]] = [
    SEGraphAgentUnknown,
    SEGraphCycle,
    SEGraphDependencyUnknown,
    SEGraphEmpty,
    SEGraphFileShared,
    SEGraphTaskDuplicated,
    SEGraphTestsMissing,
]
ALL_ERRORS: List[Type[SEGraphError]] = [SEGraphError, *SUBCLASSES]


class TestGraphErrors:
    def test_the_family_base_is_an_error(self) -> None:
        assert issubclass(SEGraphError, SEError)

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_each_refusal_belongs_to_the_family(self, error_class: Type[SEGraphError]) -> None:
        assert issubclass(error_class, SEGraphError)

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_each_error_exits_with_usage(self, error_class: Type[SEGraphError]) -> None:
        assert error_class("cause.", "action.").exit_code == ExitCode.USAGE

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_the_message_is_the_cause_and_the_action_on_two_lines(self, error_class: Type[SEGraphError]) -> None:
        error = error_class("The cause.", "The action.")
        assert error.cause == "The cause."
        assert error.message == "The cause.\nThe action."

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_the_task_ids_and_the_field_are_stored_when_given(self, error_class: Type[SEGraphError]) -> None:
        error = error_class("cause.", "action.", ["K01", "K02"], "files")
        assert error.task_ids == ["K01", "K02"]
        assert error.field == "files"

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_the_task_ids_and_the_field_default_to_empty(self, error_class: Type[SEGraphError]) -> None:
        error = error_class("cause.", "action.")
        assert error.task_ids == []
        assert error.field is None

    def test_the_task_ids_are_a_new_list(self) -> None:
        task_ids = ["K01"]
        error = SEGraphError("cause.", "action.", task_ids)
        task_ids.append("K02")
        assert error.task_ids == ["K01"]

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_each_error_is_exported_by_the_package(self, error_class: Type[SEGraphError]) -> None:
        assert error_class.__name__ in orchestrator_exceptions.__all__

    def test_the_exported_names_are_sorted(self) -> None:
        assert orchestrator_exceptions.__all__ == sorted(orchestrator_exceptions.__all__)
