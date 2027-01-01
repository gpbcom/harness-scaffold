from __future__ import annotations

# Standard library imports
import json
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.cursor.output.output import CursorOutputReader
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.extension.adapter.ai.exception import SEAdapterOutputUnreadable
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.adapter.ai.run.refusal.refusal import HookRefusal
from tests.extension.adapter.ai.output.stand_in_reader import StandInOutputReader


class TestAgentOutputReader:
    def test_a_reader_that_overrides_no_hook_does_not_know_the_tool_calls_and_refusals(self) -> None:
        output = CursorOutputReader().read("Done.", "", 0)

        assert output.tool_calls is None
        assert output.refusals is None

    def test_the_tool_calls_the_tool_reports_are_counted_by_generic_tool(self) -> None:
        stdout = json.dumps({"result": "Done.", "tool-calls": {"read": 3, "shell": 0}})

        output = StandInOutputReader().read(stdout, "", 0)

        assert output.tool_calls == [
            CountEntry(key=AgentTool.READ.value, count=3),
            CountEntry(key=AgentTool.SHELL.value, count=0),
        ]
        assert output.refusals is None

    def test_the_tool_calls_read_are_written_back_as_the_mapping_in_their_order(self) -> None:
        stdout = json.dumps({"result": "Done.", "tool-calls": {"shell": 1, "read": 3}})

        output = StandInOutputReader().read(stdout, "", 0)

        dumped = output.model_dump(mode="json", by_alias=True)
        assert list(dumped["tool_calls"].items()) == [("shell", 1), ("read", 3)]

    def test_each_hook_refusal_the_tool_reports_is_read(self) -> None:
        refusals = [{"hook": "guard_git", "tool": "shell"}, {"hook": "guard_files", "tool": "write"}]

        output = StandInOutputReader().read(json.dumps({"result": "Done.", "refusals": refusals}), "", 0)

        assert output.refusals == [
            HookRefusal(hook="guard_git", tool=AgentTool.SHELL),
            HookRefusal(hook="guard_files", tool=AgentTool.WRITE),
        ]
        assert output.tool_calls is None

    def test_no_refusal_reported_is_not_the_same_as_not_known(self) -> None:
        stdout = json.dumps({"result": "Done.", "tool-calls": {}, "refusals": []})

        output = StandInOutputReader().read(stdout, "", 0)

        assert output.tool_calls == []
        assert output.refusals == []

    @pytest.mark.parametrize(
        "tool_calls",
        [{"read": -1}, {"read": True}, {"read": 1.5}, {"read": "two"}, {"browse": 1}, {"read": 1, " read ": 2}],
    )
    def test_a_bad_tool_call_count_makes_the_output_unreadable(self, tool_calls: Dict[str, JsonValue]) -> None:
        stdout = json.dumps({"result": "Done.", "tool-calls": tool_calls})

        with pytest.raises(SEAdapterOutputUnreadable):
            StandInOutputReader().read(stdout, "", 0)

    def test_the_text_the_result_and_the_tokens_are_read_as_before(self) -> None:
        answer = json.dumps({"status": "done"})

        output = StandInOutputReader().read(json.dumps({"result": answer, "tool-calls": {"edit": 1}}), "", 0)

        assert output.text == answer
        assert output.result == [JsonEntry(key="status", value="done")]
        assert output.tokens is None
