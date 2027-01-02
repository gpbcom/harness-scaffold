from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
import hscaffold
from hscaffold.extension.adapter.ai.antigravity.instruction.setting import AntigravitySettingReader
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind


class TestAntigravitySettingReader:
    def _template(self) -> str:
        folder = Path(hscaffold.__file__).parent / "conf" / "templates" / "adapter" / "ai" / "antigravity"
        return (folder / "hooks.json").read_text(encoding="utf-8")

    def test_the_class_variables_name_the_hook_file_and_its_commands(self) -> None:
        assert AntigravitySettingReader.TOOL_ID == "antigravity"
        assert AntigravitySettingReader.SETTING_PATHS == (".agents/hooks.json",)
        assert AntigravitySettingReader.DENY_LISTS == ()
        assert AntigravitySettingReader.DENY_MAPS == ()
        assert AntigravitySettingReader.HOOK_PATHS == ("hooks.*[].hooks[].command",)

    def test_the_setting_files_are_the_hook_file_alone(self, tmp_path: Path) -> None:
        folder = tmp_path / ".agents"
        folder.mkdir()
        for name in ("hooks.json", "mcp_config.json", "rules.json"):
            (folder / name).write_text("{}", encoding="utf-8")

        assert AntigravitySettingReader().setting_files(tmp_path) == [folder / "hooks.json"]

    def test_a_project_without_a_hook_file_has_no_setting_file(self, tmp_path: Path) -> None:
        assert AntigravitySettingReader().setting_files(tmp_path) == []

    def test_each_hook_gives_one_rule_enforced_by_its_command_at_its_line(self) -> None:
        found = AntigravitySettingReader().setting_instructions(".agents/hooks.json", self._template())

        assert found is not None
        assert [(item.text, item.enforcers, item.line_start, item.line_end) for item in found] == [
            ("Run hscaffold hook guard on BeforeTool.", ["hscaffold hook guard"], 6, 6),
            ("Run hscaffold hook format-edited on AfterTool.", ["hscaffold hook format-edited"], 12, 12),
        ]
        assert {(item.path, item.read_by, item.kind) for item in found} == {
            (".agents/hooks.json", "antigravity", InstructionKind.RULE)
        }

    def test_text_that_does_not_parse_gives_none(self) -> None:
        assert AntigravitySettingReader().setting_instructions(".agents/hooks.json", "{") is None
