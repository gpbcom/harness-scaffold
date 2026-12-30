from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.adapter.ai.run.output.exception import (
    SEAgentOutputInvalidRefusals,
    SEAgentOutputInvalidToolCalls,
    SEInvalidAgentOutputException,
)
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.refusal.refusal import HookRefusal


class TestAgentOutputShaping:
    def test_tool_calls_and_refusals_are_not_known_by_default(self) -> None:
        output = AgentOutput()

        assert output.tool_calls is None
        assert output.refusals is None

    def test_valid_tool_calls_and_refusals_are_kept(self) -> None:
        output = AgentOutput.model_validate(
            {
                "tool_calls": {" read ": 3, "shell": 0},
                "refusals": [
                    HookRefusal(hook="guard-git", tool=AgentTool.SHELL),
                    {"hook": " guard-role ", "tool": "write"},
                ],
            }
        )

        assert output.tool_calls == {"read": 3, "shell": 0}
        assert output.refusals == [
            HookRefusal(hook="guard-git", tool=AgentTool.SHELL),
            HookRefusal(hook="guard-role", tool=AgentTool.WRITE),
        ]

    def test_none_leaves_tool_calls_and_refusals_not_known(self) -> None:
        output = AgentOutput.model_validate({"tool_calls": None, "refusals": None})

        assert output.tool_calls is None
        assert output.refusals is None

    def test_an_empty_tool_call_mapping_is_known_and_not_none(self) -> None:
        assert AgentOutput(tool_calls={}).tool_calls == {}

    def test_an_empty_refusal_list_means_none_reported_and_not_unknown(self) -> None:
        assert AgentOutput(refusals=[]).refusals == []

    @pytest.mark.parametrize("tool", list(AgentTool))
    def test_every_generic_tool_can_be_counted(self, tool: AgentTool) -> None:
        assert AgentOutput(tool_calls={tool.value: 1}).tool_calls == {tool.value: 1}

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("tool_calls", {"read": -1}, SEAgentOutputInvalidToolCalls),
            ("tool_calls", {"read": True}, SEAgentOutputInvalidToolCalls),
            ("tool_calls", {"read": "5"}, SEAgentOutputInvalidToolCalls),
            ("tool_calls", {"read": 1.5}, SEAgentOutputInvalidToolCalls),
            ("tool_calls", {"read": None}, SEAgentOutputInvalidToolCalls),
            ("tool_calls", {"bash": 1}, SEAgentOutputInvalidToolCalls),
            ("tool_calls", {"Read": 1}, SEAgentOutputInvalidToolCalls),
            ("tool_calls", {"": 1}, SEAgentOutputInvalidToolCalls),
            ("tool_calls", 5, SEAgentOutputInvalidToolCalls),
            ("tool_calls", ["read"], SEAgentOutputInvalidToolCalls),
            ("refusals", "guard-git", SEAgentOutputInvalidRefusals),
            ("refusals", 5, SEAgentOutputInvalidRefusals),
            ("refusals", {"hook": "guard-git", "tool": "shell"}, SEAgentOutputInvalidRefusals),
            ("refusals", ["guard-git"], SEAgentOutputInvalidRefusals),
            ("refusals", [None], SEAgentOutputInvalidRefusals),
            ("refusals", [{}], SEAgentOutputInvalidRefusals),
            ("refusals", [{"hook": "guard-git"}], SEAgentOutputInvalidRefusals),
            ("refusals", [{"hook": "", "tool": "shell"}], SEAgentOutputInvalidRefusals),
            ("refusals", [{"hook": "guard-git", "tool": "bash"}], SEAgentOutputInvalidRefusals),
            ("refusals", [{"hook": "guard-git", "tool": "shell", "colour": "red"}], SEAgentOutputInvalidRefusals),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {field: value}

        with pytest.raises(exception):
            AgentOutput.model_validate(data)

    @pytest.mark.parametrize("exception", [SEAgentOutputInvalidRefusals, SEAgentOutputInvalidToolCalls])
    def test_every_field_exception_is_an_invalid_output_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidAgentOutputException)

    def test_round_trip(self) -> None:
        output = AgentOutput(
            tool_calls={"read": 2, "edit": 1},
            refusals=[HookRefusal(hook="guard-git", tool=AgentTool.SHELL)],
        )

        assert AgentOutput.model_validate(output.model_dump()) == output
        assert AgentOutput.model_validate_json(output.model_dump_json()) == output
