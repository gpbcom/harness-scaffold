from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.instruction.setting.setting import SettingReader
from hscaffold.extension.adapter.ai.codex.instruction.setting import CodexSettingReader
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind


class TestCodexSettingReader:
    HOOKS = (
        '{"hooks": {"PreToolUse": [{"command": "hscaffold hook guard-git --tool codex"}, '
        '{"command": "hscaffold hook guard-confirm --tool codex"}], '
        '"PostToolUse": [{"command": "hscaffold hook format-edited --tool codex"}]}}\n'
    )
    SPREAD_HOOKS = """{
  "hooks": {
    "PreToolUse": [
      {"command": "hscaffold hook guard-git --tool codex"}
    ],
    "PostToolUse": [
      {"command": "hscaffold hook format-edited --tool codex"}
    ]
  }
}
"""
    CONFIG = """# Codex settings of sample, managed by the harness.
approval_policy = "on-request"
sandbox_mode = "workspace-write"

[mcp_servers]
"""

    def _write(self, root: Path, name: str) -> None:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")

    def test_the_class_variables_name_the_tools_files_and_keys(self) -> None:
        assert issubclass(CodexSettingReader, SettingReader)
        assert CodexSettingReader.TOOL_ID == "codex"
        assert CodexSettingReader.SETTING_PATHS == (".codex/config.toml", ".codex/hooks.json")
        assert CodexSettingReader.DENY_LISTS == ()
        assert CodexSettingReader.DENY_MAPS == ()
        assert CodexSettingReader.HOOK_PATHS == ("hooks.*[].command",)

    def test_the_setting_files_are_the_configuration_then_the_hooks(self, tmp_path: Path) -> None:
        self._write(tmp_path, ".codex/hooks.json")
        self._write(tmp_path, ".codex/config.toml")
        self._write(tmp_path, ".codex/rules/hscaffold.rules")
        found = CodexSettingReader().setting_files(tmp_path)
        assert [path.relative_to(tmp_path).as_posix() for path in found] == [".codex/config.toml", ".codex/hooks.json"]

    def test_each_hook_of_the_one_line_file_is_one_rule(self) -> None:
        found = CodexSettingReader().setting_instructions(".codex/hooks.json", self.HOOKS)
        assert found is not None
        assert sorted((item.line_start, item.line_end, item.text, item.enforcers) for item in found) == [
            (
                1,
                1,
                "Run hscaffold hook format-edited --tool codex on PostToolUse.",
                ["hscaffold hook format-edited --tool codex"],
            ),
            (
                1,
                1,
                "Run hscaffold hook guard-confirm --tool codex on PreToolUse.",
                ["hscaffold hook guard-confirm --tool codex"],
            ),
            (
                1,
                1,
                "Run hscaffold hook guard-git --tool codex on PreToolUse.",
                ["hscaffold hook guard-git --tool codex"],
            ),
        ]
        assert {(item.kind, item.path, item.read_by) for item in found} == {
            (InstructionKind.RULE, ".codex/hooks.json", "codex")
        }

    def test_each_hook_cites_the_line_of_its_command(self) -> None:
        found = CodexSettingReader().setting_instructions(".codex/hooks.json", self.SPREAD_HOOKS)
        assert found is not None
        assert [(item.line_start, item.line_end, item.enforcers) for item in found] == [
            (4, 4, ["hscaffold hook guard-git --tool codex"]),
            (7, 7, ["hscaffold hook format-edited --tool codex"]),
        ]

    def test_the_approval_policy_of_the_configuration_gives_no_rule(self) -> None:
        assert CodexSettingReader().setting_instructions(".codex/config.toml", self.CONFIG) == []

    @pytest.mark.parametrize(
        ("path", "text"),
        [
            (".codex/hooks.json", '{"hooks": '),
            (".codex/config.toml", "approval_policy = \n"),
            (".codex/rules/a.rules", "{}"),
        ],
    )
    def test_a_file_that_does_not_parse_gives_none(self, path: str, text: str) -> None:
        assert CodexSettingReader().setting_instructions(path, text) is None
