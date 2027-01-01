from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.entry.count.count import CountEntry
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

        assert output.tool_calls == [CountEntry(key="read", count=3), CountEntry(key="shell", count=0)]
        assert output.refusals == [
            HookRefusal(hook="guard-git", tool=AgentTool.SHELL),
            HookRefusal(hook="guard-role", tool=AgentTool.WRITE),
        ]

    def test_none_leaves_tool_calls_and_refusals_not_known(self) -> None:
        output = AgentOutput.model_validate({"tool_calls": None, "refusals": None})

        assert output.tool_calls is None
        assert output.refusals is None

    def test_an_empty_tool_call_mapping_is_known_and_not_none(self) -> None:
        assert AgentOutput.model_validate({"tool_calls": {}}).tool_calls == []

    def test_an_empty_refusal_list_means_none_reported_and_not_unknown(self) -> None:
        assert AgentOutput(refusals=[]).refusals == []

    @pytest.mark.parametrize("tool", list(AgentTool))
    def test_every_generic_tool_can_be_counted(self, tool: AgentTool) -> None:
        output = AgentOutput.model_validate({"tool_calls": {tool.value: 1}})

        assert output.tool_calls == [CountEntry(key=tool.value, count=1)]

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
            ("tool_calls", [{"key": "bash", "count": 1}], SEAgentOutputInvalidToolCalls),
            ("tool_calls", [{"key": "read", "count": -1}], SEAgentOutputInvalidToolCalls),
            ("tool_calls", [{"key": "read"}], SEAgentOutputInvalidToolCalls),
            ("tool_calls", [{"key": "read", "count": 1}, {"key": "read", "count": 2}], SEAgentOutputInvalidToolCalls),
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

    @pytest.mark.parametrize(
        "tool_calls",
        [[CountEntry(key="read", count=2)], [{"key": "read", "count": 2}]],
    )
    def test_tool_calls_of_entries_or_of_their_mappings_are_accepted(self, tool_calls: List[CountEntry]) -> None:
        output = AgentOutput.model_validate({"tool_calls": tool_calls})

        assert output.tool_calls == [CountEntry(key="read", count=2)]

    @pytest.mark.parametrize("mapping", [{}, {"shell": 2, "edit": 0}])
    def test_tool_calls_are_written_back_as_the_mapping_they_were(self, mapping: Dict[str, int]) -> None:
        output = AgentOutput.model_validate({"tool_calls": mapping})

        for dumped in (output.model_dump(), output.model_dump(mode="json", by_alias=True)):
            assert list(dumped["tool_calls"].items()) == list(mapping.items())

    def test_unknown_tool_calls_are_written_as_none(self) -> None:
        assert AgentOutput().model_dump()["tool_calls"] is None
        assert AgentOutput().model_dump(mode="json", by_alias=True)["tool_calls"] is None

    def test_round_trip(self) -> None:
        output = AgentOutput.model_validate(
            {
                "tool_calls": {"read": 2, "edit": 1},
                "refusals": [HookRefusal(hook="guard-git", tool=AgentTool.SHELL)],
            }
        )

        assert AgentOutput.model_validate(output.model_dump()) == output
        assert AgentOutput.model_validate_json(output.model_dump_json()) == output
