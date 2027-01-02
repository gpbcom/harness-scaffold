from __future__ import annotations

# Standard library imports
import json
import logging
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind
from hscaffold.model.extension.adapter.ai.instruction.instruction import ToolInstruction
from tests.core.instruction.setting.setting.stand_in_setting import StandInSettingReader


class TestSettingHook:
    def read(self, path: str, text: str) -> List[ToolInstruction]:
        found = StandInSettingReader().setting_instructions(path, text)
        assert found is not None
        return found

    def test_a_nested_hook_command_is_an_instruction_of_its_event(self) -> None:
        data = {
            "hooks": {
                "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "  guard.sh  "}]}],
                "Stop": [{"hooks": [{"command": "check.sh"}]}],
            }
        }
        found = self.read(".stand-in/settings.json", json.dumps(data, indent=2))
        assert [instruction.text for instruction in found] == [
            "Run guard.sh on PreToolUse.",
            "Run check.sh on Stop.",
        ]
        assert [instruction.enforcers for instruction in found] == [["guard.sh"], ["check.sh"]]

    def test_a_flat_hook_command_is_an_instruction_of_its_event(self) -> None:
        data = {"hooks": {"after-edit": [{"command": "format.sh"}]}}
        found = self.read(".stand-in/hooks/a.json", json.dumps(data, indent=2))
        assert [(instruction.text, instruction.enforcers) for instruction in found] == [
            ("Run format.sh on after-edit.", ["format.sh"])
        ]

    def test_a_toml_hook_command_is_an_instruction(self) -> None:
        text = '[[hooks.PostToolUse]]\ncommand = "lint.sh"\n'
        found = self.read(".stand-in/config.toml", text)
        assert [instruction.text for instruction in found] == ["Run lint.sh on PostToolUse."]

    def test_a_hook_path_without_a_star_has_an_empty_event(self) -> None:
        found = self.read("settings.json", '{"notify": {"command": "ping.sh"}}')
        assert [instruction.text for instruction in found] == ["Run ping.sh on ."]

    def test_a_hook_is_a_rule_of_the_tool(self) -> None:
        found = self.read("settings.json", '{"hooks": {"Stop": [{"command": "check.sh"}]}}')
        assert found[0].kind is InstructionKind.RULE
        assert found[0].read_by == "stand-in"
        assert found[0].path == "settings.json"

    def test_blank_and_non_text_commands_are_skipped(self) -> None:
        commands = ["", "  ", 3, None, False, ["x"], {"a": "b"}, "check.sh"]
        data = {"hooks": {"Stop": [{"command": command} for command in commands]}}
        found = self.read("settings.json", json.dumps(data, indent=2))
        assert [instruction.text for instruction in found] == ["Run check.sh on Stop."]

    @pytest.mark.parametrize(
        "data",
        [
            {"hooks": []},
            {"hooks": "check.sh"},
            {"hooks": {"Stop": "check.sh"}},
            {"hooks": {"Stop": ["check.sh"]}},
            {"hooks": {"Stop": [{"hooks": "check.sh"}]}},
        ],
    )
    def test_a_hook_of_another_shape_gives_no_instruction(self, data: Dict[str, JsonValue]) -> None:
        assert self.read("settings.json", json.dumps(data)) == []

    def test_no_value_is_logged(self, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        data = {"hooks": {"Stop": [{"command": "token-9f3a.sh"}]}, "permissions": {"deny": ["secret-7c1b"]}}
        self.read("settings.json", json.dumps(data))
        assert "token-9f3a" not in caplog.text
        assert "secret-7c1b" not in caplog.text
