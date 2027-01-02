from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.instruction.setting.setting import SettingReader
from hscaffold.extension.adapter.ai.cursor.instruction.setting import CursorSettingReader
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind


class TestCursorSettingReader:
    HOOKS = """{
  "version": 1,
  "hooks": {
    "beforeShellExecution": [
      {
        "command": "hscaffold hook guard-git --tool cursor",
        "failClosed": true
      }
    ],
    "afterFileEdit": [
      {
        "command": "hscaffold hook format-edited --tool cursor"
      }
    ],
    "stop": [
      {
        "command": "hscaffold hook check-touched --tool cursor"
      }
    ]
  }
}
"""
    CONFIG = """[permission]
deny = ["git commit", "git push"]

[mcp_servers]
"""

    def _write(self, root: Path, name: str) -> None:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")

    def test_the_class_variables_name_the_tools_files_and_keys(self) -> None:
        assert issubclass(CursorSettingReader, SettingReader)
        assert CursorSettingReader.TOOL_ID == "cursor"
        assert CursorSettingReader.SETTING_PATHS == (".cursor/hooks.json", ".grok/hooks", ".grok/config.toml")
        assert CursorSettingReader.DENY_LISTS == ("permission.deny[]",)
        assert CursorSettingReader.DENY_MAPS == ()
        assert CursorSettingReader.HOOK_PATHS == ("hooks.*[].command",)

    def test_the_setting_files_expand_the_grok_hooks_folder_in_order(self, tmp_path: Path) -> None:
        for name in (
            ".grok/config.toml",
            ".grok/hooks/hscaffold.json",
            ".grok/hooks/another.json",
            ".grok/hooks/notes.md",
            ".grok/hooks/nested/deep.json",
            ".cursor/hooks.json",
            ".cursor/mcp.json",
        ):
            self._write(tmp_path, name)
        found = CursorSettingReader().setting_files(tmp_path)
        assert [path.relative_to(tmp_path).as_posix() for path in found] == [
            ".cursor/hooks.json",
            ".grok/hooks/another.json",
            ".grok/hooks/hscaffold.json",
            ".grok/config.toml",
        ]

    @pytest.mark.parametrize("path", [".cursor/hooks.json", ".grok/hooks/hscaffold.json"])
    def test_each_hook_is_one_rule_at_its_line(self, path: str) -> None:
        found = CursorSettingReader().setting_instructions(path, self.HOOKS)
        assert found is not None
        assert [(item.line_start, item.line_end, item.text, item.enforcers) for item in found] == [
            (
                6,
                6,
                "Run hscaffold hook guard-git --tool cursor on beforeShellExecution.",
                ["hscaffold hook guard-git --tool cursor"],
            ),
            (
                12,
                12,
                "Run hscaffold hook format-edited --tool cursor on afterFileEdit.",
                ["hscaffold hook format-edited --tool cursor"],
            ),
            (
                17,
                17,
                "Run hscaffold hook check-touched --tool cursor on stop.",
                ["hscaffold hook check-touched --tool cursor"],
            ),
        ]
        assert {(item.kind, item.path, item.read_by) for item in found} == {(InstructionKind.RULE, path, "cursor")}

    def test_each_denied_command_of_grok_is_one_rule_at_its_line(self) -> None:
        found = CursorSettingReader().setting_instructions(".grok/config.toml", self.CONFIG)
        assert found is not None
        assert sorted((item.line_start, item.line_end, item.text, item.enforcers) for item in found) == [
            (2, 2, "Deny git commit.", []),
            (2, 2, "Deny git push.", []),
        ]
        assert {(item.kind, item.path, item.read_by) for item in found} == {
            (InstructionKind.RULE, ".grok/config.toml", "cursor")
        }

    @pytest.mark.parametrize(
        ("path", "text"),
        [
            (".cursor/hooks.json", '{"hooks": '),
            (".grok/config.toml", "[permission\n"),
            (".cursor/rules/a.mdc", "{}"),
        ],
    )
    def test_a_file_that_does_not_parse_gives_none(self, path: str, text: str) -> None:
        assert CursorSettingReader().setting_instructions(path, text) is None
