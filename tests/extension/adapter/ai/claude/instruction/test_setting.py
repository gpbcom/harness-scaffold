from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.instruction.setting.setting import SettingReader
from hscaffold.extension.adapter.ai.claude.instruction.setting import ClaudeCodeSettingReader
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind


class TestClaudeCodeSettingReader:
    SETTINGS = """{
  "permissions": {
    "allow": [
      "Bash(hscaffold doctor)"
    ],
    "deny": [
      "Bash(git commit:*)",
      "Bash(git push:*)"
    ]
  },
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "hscaffold hook guard-git",
            "timeout": 10,
            "onFailure": "block"
          },
          {
            "type": "command",
            "command": "hscaffold hook guard-confirm"
          }
        ]
      }
    ],
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "hscaffold hook sync-branches"
          }
        ]
      }
    ]
  },
  "statusLine": {
    "type": "command",
    "command": "hscaffold status-line"
  }
}
"""

    def _write(self, root: Path, name: str) -> None:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")

    def test_the_class_variables_name_the_tools_files_and_keys(self) -> None:
        assert issubclass(ClaudeCodeSettingReader, SettingReader)
        assert ClaudeCodeSettingReader.TOOL_ID == "claude-code"
        assert ClaudeCodeSettingReader.SETTING_PATHS == (".claude/settings.json",)
        assert ClaudeCodeSettingReader.DENY_LISTS == ("permissions.deny[]",)
        assert ClaudeCodeSettingReader.DENY_MAPS == ()
        assert ClaudeCodeSettingReader.HOOK_PATHS == ("hooks.*[].hooks[].command",)

    def test_the_setting_files_are_the_project_settings_file(self, tmp_path: Path) -> None:
        self._write(tmp_path, ".claude/settings.json")
        self._write(tmp_path, ".claude/settings.local.json")
        self._write(tmp_path, ".claude/rules/index.md")
        found = ClaudeCodeSettingReader().setting_files(tmp_path)
        assert [path.relative_to(tmp_path).as_posix() for path in found] == [".claude/settings.json"]

    def test_a_project_without_settings_has_no_setting_file(self, tmp_path: Path) -> None:
        assert ClaudeCodeSettingReader().setting_files(tmp_path) == []

    def test_each_denied_action_and_each_hook_is_one_rule_at_its_line(self) -> None:
        found = ClaudeCodeSettingReader().setting_instructions(".claude/settings.json", self.SETTINGS)
        assert found is not None
        assert [(item.line_start, item.line_end, item.text, item.enforcers) for item in found] == [
            (7, 7, "Deny Bash(git commit:*).", []),
            (8, 8, "Deny Bash(git push:*).", []),
            (18, 18, "Run hscaffold hook guard-git on PreToolUse.", ["hscaffold hook guard-git"]),
            (24, 24, "Run hscaffold hook guard-confirm on PreToolUse.", ["hscaffold hook guard-confirm"]),
            (34, 34, "Run hscaffold hook sync-branches on SessionStart.", ["hscaffold hook sync-branches"]),
        ]
        assert {(item.kind, item.path, item.read_by) for item in found} == {
            (InstructionKind.RULE, ".claude/settings.json", "claude-code")
        }

    @pytest.mark.parametrize(
        ("path", "text"),
        [
            (".claude/settings.json", '{"hooks": '),
            (".claude/settings.yaml", "{}"),
        ],
    )
    def test_a_file_that_does_not_parse_gives_none(self, path: str, text: str) -> None:
        assert ClaudeCodeSettingReader().setting_instructions(path, text) is None
