from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.engine.orchestrator.run.agent import exception as agent_run_exceptions
from hscaffold.engine.orchestrator.run.agent.exception import (
    SEAgentAnswerInvalid,
    SEAgentNotDone,
    SEAgentOutputUnreadable,
    SEAgentRunError,
    SEAgentTimeout,
    SEAgentUnavailable,
)

SUBCLASSES: List[Type[SEAgentRunError]] = [SEAgentOutputUnreadable, SEAgentTimeout, SEAgentUnavailable]
ALL_ERRORS: List[Type[SEAgentRunError]] = [SEAgentRunError, *SUBCLASSES]
ONE_OFF_ERRORS: List[Type[SEAgentRunError]] = [SEAgentAnswerInvalid, SEAgentNotDone]


class TestAgentRunErrors:
    def test_the_family_base_is_an_error(self) -> None:
        assert issubclass(SEAgentRunError, SEError)

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_each_refusal_belongs_to_the_family(self, error_class: Type[SEAgentRunError]) -> None:
        assert issubclass(error_class, SEAgentRunError)

    @pytest.mark.parametrize("error_class", ONE_OFF_ERRORS)
    def test_each_one_off_error_is_a_direct_subclass_of_the_base(self, error_class: Type[SEAgentRunError]) -> None:
        assert error_class.__bases__ == (SEAgentRunError,)

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_the_task_id_and_the_tool_are_stripped_and_kept(self, error_class: Type[SEAgentRunError]) -> None:
        error = error_class("  T1.01 ", " Stand-in Tool\n", "The cause.", "The action.")
        assert (error.task_id, error.tool) == ("T1.01", "Stand-in Tool")

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_the_message_holds_the_cause_and_the_action(self, error_class: Type[SEAgentRunError]) -> None:
        error = error_class("T1.01", "Stand-in Tool", "The Stand-in Tool failed.", "Run it again.")
        assert str(error) == "The Stand-in Tool failed.\nRun it again."

    def test_a_refused_answer_keeps_its_stripped_attributes(self) -> None:
        error = SEAgentAnswerInvalid(
            "  T1.01 ", " Stand-in Tool\n", " reviewer ", "\tverdict\n", "The cause.", "The action."
        )
        assert (error.task_id, error.tool, error.kind, error.field) == ("T1.01", "Stand-in Tool", "reviewer", "verdict")

    def test_a_refused_answer_holds_its_cause_and_its_action(self) -> None:
        error = SEAgentAnswerInvalid(
            "T1.01", "Stand-in Tool", "reviewer", "verdict", "The answer was refused.", "Run it again."
        )
        assert str(error) == "The answer was refused.\nRun it again."

    def test_a_run_not_done_keeps_its_stripped_attributes(self) -> None:
        error = SEAgentNotDone("  T1.01 ", " Stand-in Tool\n", " blocked\n", "The cause.", "The action.")
        assert (error.task_id, error.tool, error.status) == ("T1.01", "Stand-in Tool", "blocked")

    def test_a_run_not_done_holds_its_cause_and_its_action(self) -> None:
        error = SEAgentNotDone("T1.01", "Stand-in Tool", "failed", "The run failed.", "Run it again.")
        assert str(error) == "The run failed.\nRun it again."

    def test_the_package_exports_every_error_in_sorted_order(self) -> None:
        assert agent_run_exceptions.__all__ == sorted(agent_run_exceptions.__all__)
        exported = set(agent_run_exceptions.__all__)
        assert {error_class.__name__ for error_class in [*ALL_ERRORS, *ONE_OFF_ERRORS]} <= exported
