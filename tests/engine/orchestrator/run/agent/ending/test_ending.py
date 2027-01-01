from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import Dict, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.agent.ending.ending import AgentEnding
from hscaffold.engine.orchestrator.run.agent.exception import (
    SEAgentOutputUnreadable,
    SEAgentTimeout,
    SEAgentUnavailable,
)
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.engine.orchestrator.run.agent.enums import AgentEndCause
from hscaffold.model.extension.adapter.ai.run.enums import AgentStatus
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.result.result import AgentResult


class TestAgentEnding:
    def _result(self, text: str, result: Optional[Dict[str, JsonValue]] = None) -> AgentResult:
        moment = datetime.now(UTC)
        return AgentResult(
            task_id="T9.01",
            status=AgentStatus.DONE,
            output=AgentOutput(
                text=text,
                result=None if result is None else [JsonEntry(key=key, value=value) for key, value in result.items()],
            ),
            started=moment,
            ended=moment,
        )

    def _unreadable(self, cause: str) -> SEAgentOutputUnreadable:
        return SEAgentOutputUnreadable("T9.01", "Stand-in Tool", cause, "Run the agent again.")

    @pytest.mark.parametrize(
        "text",
        ["Stopped: MAX TURNS reached.", "error: max_turns", "The Maximum Number Of Turns was used.", "Turn limit hit."],
    )
    def test_the_turn_markers_give_the_turn_limit_whatever_the_case(self, text: str) -> None:
        assert AgentEnding().cause_of(text) == AgentEndCause.TURN_LIMIT

    @pytest.mark.parametrize(
        "text",
        ["The Context Window is full.", "context length exceeded", "Prompt is too long.", "We are OUT OF CONTEXT."],
    )
    def test_the_context_markers_give_out_of_context_whatever_the_case(self, text: str) -> None:
        assert AgentEnding().cause_of(text) == AgentEndCause.OUT_OF_CONTEXT

    def test_the_turn_limit_comes_before_the_context(self) -> None:
        assert AgentEnding().cause_of("max turns, and the context window too") == AgentEndCause.TURN_LIMIT

    @pytest.mark.parametrize("text", ["", "All done.", "Fine."])
    def test_a_text_with_no_marker_gives_none(self, text: str) -> None:
        assert AgentEnding().cause_of(text) is None

    def test_a_missing_result_gives_no_answer(self) -> None:
        assert AgentEnding().ending(None) == AgentEndCause.NO_ANSWER

    def test_an_unreadable_output_with_no_marker_gives_no_answer(self) -> None:
        assert AgentEnding().ending(None, self._unreadable("The output is empty.")) == AgentEndCause.NO_ANSWER

    def test_an_unreadable_output_naming_a_marker_gives_its_cause(self) -> None:
        error = self._unreadable("The tool stopped at its max turns.")
        assert AgentEnding().ending(None, error) == AgentEndCause.TURN_LIMIT

    def test_an_unreadable_output_naming_the_context_gives_out_of_context(self) -> None:
        error = self._unreadable("The prompt is too long.")
        assert AgentEnding().ending(None, error) == AgentEndCause.OUT_OF_CONTEXT

    def test_a_result_with_a_structured_answer_gives_none_even_when_its_text_names_a_marker(self) -> None:
        result = self._result("max turns", {"status": "done"})
        assert AgentEnding().ending(result) is None

    def test_a_result_with_no_structured_answer_gives_the_cause_of_its_text(self) -> None:
        assert AgentEnding().ending(self._result("Error: max turns reached.")) == AgentEndCause.TURN_LIMIT
        assert AgentEnding().ending(self._result("The context window is full.")) == AgentEndCause.OUT_OF_CONTEXT

    def test_a_result_with_no_structured_answer_and_no_marker_gives_none(self) -> None:
        assert AgentEnding().ending(self._result("All done.")) is None

    @pytest.mark.parametrize(
        "error",
        [
            SEAgentTimeout("T9.01", "Stand-in Tool", "The agent timed out.", "Raise the timeout."),
            SEAgentUnavailable("T9.01", "Stand-in Tool", "The tool is missing.", "Install it."),
        ],
    )
    def test_a_timeout_and_an_unavailable_tool_are_not_endings_to_retry(self, error: SEAgentTimeout) -> None:
        assert AgentEnding().ending(None, error) is None
