from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# First-party imports
import hscaffold
from hscaffold.extension.adapter.ai.opencode.instruction.setting import OpenCodeSettingReader
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind


class TestOpenCodeSettingReader:
    def _template(self) -> str:
        folder = Path(hscaffold.__file__).parent / "conf" / "templates" / "adapter" / "ai" / "opencode"
        return (folder / "opencode.json").read_text(encoding="utf-8")

    def test_the_class_variables_name_the_config_file_and_its_permission_map(self) -> None:
        assert OpenCodeSettingReader.TOOL_ID == "opencode"
        assert OpenCodeSettingReader.SETTING_PATHS == ("opencode.json",)
        assert OpenCodeSettingReader.DENY_LISTS == ()
        assert OpenCodeSettingReader.DENY_MAPS == ("permission",)
        assert OpenCodeSettingReader.HOOK_PATHS == ()

    def test_the_setting_files_are_the_config_file_alone(self, tmp_path: Path) -> None:
        (tmp_path / "opencode.json").write_text("{}", encoding="utf-8")
        (tmp_path / "package.json").write_text("{}", encoding="utf-8")

        assert OpenCodeSettingReader().setting_files(tmp_path) == [tmp_path / "opencode.json"]

    def test_a_project_without_a_config_file_has_no_setting_file(self, tmp_path: Path) -> None:
        assert OpenCodeSettingReader().setting_files(tmp_path) == []

    def test_each_denied_action_gives_one_rule_without_enforcer_at_its_line(self) -> None:
        found = OpenCodeSettingReader().setting_instructions("opencode.json", self._template())

        assert found is not None
        assert [(item.text, item.line_start, item.line_end) for item in found] == [
            ("Deny bash git commit*.", 5, 5),
            ("Deny bash git merge*.", 6, 6),
            ("Deny bash git rebase*.", 7, 7),
            ("Deny bash git stash*.", 8, 8),
            ("Deny bash git reset*.", 9, 9),
            ("Deny bash git push*.", 10, 10),
        ]
        assert all(item.enforcers == [] for item in found)
        assert {(item.path, item.read_by, item.kind) for item in found} == {
            ("opencode.json", "opencode", InstructionKind.RULE)
        }

    def test_an_action_that_is_not_denied_gives_no_rule(self) -> None:
        text = json.dumps({"permission": {"edit": "allow", "bash": {"git push*": "ask"}}}, indent=2)

        assert OpenCodeSettingReader().setting_instructions("opencode.json", text) == []

    def test_text_that_does_not_parse_gives_none(self) -> None:
        assert OpenCodeSettingReader().setting_instructions("opencode.json", "{") is None
