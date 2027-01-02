from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.instruction.setting.setting import SettingReader
from hscaffold.extension.adapter.ai.gemini.instruction.setting import GeminiSettingReader
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind


class TestGeminiSettingReader:
    SETTINGS = """{
  "tools": {
    "exclude": [
      "run_shell_command(git commit)",
      "run_shell_command(git push)"
    ]
  },
  "hooks": {
    "BeforeTool": [
      {
        "matcher": "run_shell_command",
        "hooks": [
          {
            "type": "command",
            "command": "hscaffold hook guard-git --tool gemini"
          }
        ]
      }
    ],
    "AfterTool": [
      {
        "matcher": "write_file|replace",
        "hooks": [
          {
            "type": "command",
            "command": "hscaffold hook format-edited --tool gemini"
          }
        ]
      }
    ]
  },
  "mcpServers": {}
}
"""

    def _write(self, root: Path, name: str) -> None:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")

    def test_the_class_variables_name_the_tools_files_and_keys(self) -> None:
        assert issubclass(GeminiSettingReader, SettingReader)
        assert GeminiSettingReader.TOOL_ID == "gemini"
        assert GeminiSettingReader.SETTING_PATHS == (".gemini/settings.json",)
        assert GeminiSettingReader.DENY_LISTS == ("tools.exclude[]",)
        assert GeminiSettingReader.DENY_MAPS == ()
        assert GeminiSettingReader.HOOK_PATHS == ("hooks.*[].hooks[].command",)

    def test_the_setting_files_are_the_project_settings_file(self, tmp_path: Path) -> None:
        self._write(tmp_path, ".gemini/settings.json")
        self._write(tmp_path, ".gemini/commands/ticket-run.toml")
        found = GeminiSettingReader().setting_files(tmp_path)
        assert [path.relative_to(tmp_path).as_posix() for path in found] == [".gemini/settings.json"]

    def test_each_excluded_tool_and_each_hook_is_one_rule_at_its_line(self) -> None:
        found = GeminiSettingReader().setting_instructions(".gemini/settings.json", self.SETTINGS)
        assert found is not None
        assert [(item.line_start, item.line_end, item.text, item.enforcers) for item in found] == [
            (4, 4, "Deny run_shell_command(git commit).", []),
            (5, 5, "Deny run_shell_command(git push).", []),
            (
                15,
                15,
                "Run hscaffold hook guard-git --tool gemini on BeforeTool.",
                ["hscaffold hook guard-git --tool gemini"],
            ),
            (
                26,
                26,
                "Run hscaffold hook format-edited --tool gemini on AfterTool.",
                ["hscaffold hook format-edited --tool gemini"],
            ),
        ]
        assert {(item.kind, item.path, item.read_by) for item in found} == {
            (InstructionKind.RULE, ".gemini/settings.json", "gemini")
        }

    @pytest.mark.parametrize(
        ("path", "text"),
        [
            (".gemini/settings.json", '{"tools": '),
            (".gemini/settings.yaml", "{}"),
        ],
    )
    def test_a_file_that_does_not_parse_gives_none(self, path: str, text: str) -> None:
        assert GeminiSettingReader().setting_instructions(path, text) is None
