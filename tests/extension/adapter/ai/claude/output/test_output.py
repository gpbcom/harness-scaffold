from __future__ import annotations

# Standard library imports
import json
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.adapter.ai.run.refusal.refusal import HookRefusal

BASH_DENIAL: Dict[str, JsonValue] = {
    "tool_name": "Bash",
    "tool_use_id": "toolu_01",
    "tool_input": {"command": "curl example.com"},
}
EDIT_DENIAL: Dict[str, JsonValue] = {
    "tool_name": "Edit",
    "tool_use_id": "toolu_02",
    "tool_input": {"file_path": "/etc/hosts"},
}


def a_stdout(extra: Dict[str, JsonValue]) -> str:
    return json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": "Done.", **extra})


class TestClaudeCodeOutputReader:
    @pytest.mark.parametrize("extra", [{}, {"permission_denials": None}, {"permission_denials": "none"}])
    def test_an_output_without_a_list_of_denials_has_unknown_refusals(self, extra: Dict[str, JsonValue]) -> None:
        output = ClaudeCodeAdapter().read_output(a_stdout(extra), "", 0)

        assert output.refusals is None

    def test_an_empty_list_of_denials_gives_no_refusal(self) -> None:
        output = ClaudeCodeAdapter().read_output(a_stdout({"permission_denials": []}), "", 0)

        assert output.refusals == []

    def test_each_denied_shell_command_is_a_refusal_of_the_sandbox(self) -> None:
        denials: List[JsonValue] = [BASH_DENIAL, EDIT_DENIAL, BASH_DENIAL]

        output = ClaudeCodeAdapter().read_output(a_stdout({"permission_denials": denials}), "", 0)

        refusal = HookRefusal(hook="sandbox", tool=AgentTool.SHELL)
        assert output.refusals == [refusal, refusal]

    def test_a_denial_that_is_not_a_mapping_is_left_out(self) -> None:
        stdout = a_stdout({"permission_denials": ["Bash", BASH_DENIAL]})

        output = ClaudeCodeAdapter().read_output(stdout, "", 0)

        assert output.refusals == [HookRefusal(hook="sandbox", tool=AgentTool.SHELL)]
