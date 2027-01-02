from __future__ import annotations

# Standard library imports
import json
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind
from hscaffold.model.extension.adapter.ai.instruction.instruction import ToolInstruction
from tests.core.instruction.setting.setting.stand_in_setting import StandInSettingReader


class TestSettingDeny:
    def read(self, path: str, text: str) -> List[ToolInstruction]:
        found = StandInSettingReader().setting_instructions(path, text)
        assert found is not None
        return found

    def test_each_item_of_a_json_deny_list_is_an_instruction(self) -> None:
        text = json.dumps({"permissions": {"deny": ["Bash(rm -rf /)", "  Read(.env)  "]}}, indent=2)
        found = self.read(".stand-in/settings.json", text)
        assert [instruction.text for instruction in found] == ["Deny Bash(rm -rf /).", "Deny Read(.env)."]

    def test_each_item_of_a_toml_deny_list_is_an_instruction(self) -> None:
        text = '[permission]\ndeny = [\n  "curl",\n  "wget",\n]\n'
        found = self.read(".stand-in/config.toml", text)
        assert [instruction.text for instruction in found] == ["Deny curl.", "Deny wget."]

    def test_each_deny_leaf_of_a_deny_map_is_an_action_made_of_its_keys(self) -> None:
        permission = {"edit": "deny", "read": "allow", "bash": {"git push*": " deny ", "ls": "ask"}}
        found = self.read(".stand-in/settings.json", json.dumps({"permission": permission}, indent=2))
        assert [instruction.text for instruction in found] == ["Deny edit.", "Deny bash git push*."]

    def test_a_deny_map_of_a_toml_table_is_read(self) -> None:
        text = '[permission.bash]\n"git push*" = "deny"\nls = "allow"\n'
        found = self.read(".stand-in/config.toml", text)
        assert [instruction.text for instruction in found] == ["Deny bash git push*."]

    @pytest.mark.parametrize(
        "data",
        [{"permissions": {"deny": ["Write"]}}, {"permission": {"Write": "deny"}}],
        ids=["list", "map"],
    )
    def test_a_denied_action_is_a_rule_of_the_tool_without_enforcers(self, data: Dict[str, JsonValue]) -> None:
        found = self.read(".stand-in/settings.json", json.dumps(data, indent=2))
        assert len(found) == 1
        assert found[0].kind is InstructionKind.RULE
        assert found[0].enforcers == []
        assert found[0].read_by == "stand-in"
        assert found[0].path == ".stand-in/settings.json"

    def test_blank_and_non_text_items_are_skipped(self) -> None:
        items = ["", "   ", 1, None, True, {}, ["nested"], "ls"]
        found = self.read("settings.json", json.dumps({"permissions": {"deny": items}}, indent=2))
        assert [instruction.text for instruction in found] == ["Deny ls."]

    @pytest.mark.parametrize(
        "data",
        [
            {},
            {"permissions": "deny"},
            {"permissions": {"deny": "rm"}},
            {"permissions": ["deny"]},
            {"permission": "deny"},
            {"permission": {"bash": ["deny"], "edit": 1}},
        ],
    )
    def test_a_value_of_another_shape_gives_no_instruction(self, data: Dict[str, JsonValue]) -> None:
        assert self.read("settings.json", json.dumps(data)) == []

    def test_the_suffix_of_the_path_is_read_in_lower_case(self) -> None:
        found = self.read("SETTINGS.JSON", '{"permissions": {"deny": ["ls"]}}')
        assert [instruction.text for instruction in found] == ["Deny ls."]
