from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.claude.instruction.reader import ClaudeCodeInstructionReader
from hscaffold.extension.adapter.ai.claude.instruction.setting import ClaudeCodeSettingReader
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind


class TestClaudeCodeInstructionReader:
    def _write(self, root: Path, name: str, text: str) -> Path:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_the_tool_id_is_the_adapters_id(self) -> None:
        assert ClaudeCodeInstructionReader.TOOL_ID == ClaudeCodeAdapter.ID == "claude-code"

    def test_the_adapter_gives_its_own_reader(self) -> None:
        assert isinstance(ClaudeCodeAdapter().instruction_reader(), ClaudeCodeInstructionReader)

    @pytest.mark.parametrize("name", ["CLAUDE.md"])
    def test_three_bullets_give_three_rules_read_by_the_tool(self, name: str) -> None:
        text = "- Keep functions small.\n- Avoid global state.\n- Write tests first.\n"
        found = ClaudeCodeInstructionReader().split(name, text)
        assert [item.kind for item in found] == [InstructionKind.RULE] * 3
        assert [(item.line_start, item.line_end) for item in found] == [(1, 1), (2, 2), (3, 3)]
        assert {item.read_by for item in found} == {"claude-code"}

    def test_an_at_include_is_one_include_and_no_instruction(self) -> None:
        reader = ClaudeCodeInstructionReader()
        assert reader.split("CLAUDE.md", "@AGENT.md\n") == []
        found = reader.includes("@AGENT.md\n")
        assert [item.target for item in found] == ["AGENT.md"]

    def test_the_files_of_a_project_are_its_markdown_files_sorted(self, tmp_path: Path) -> None:
        self._write(tmp_path, "CLAUDE.md", "- One.\n")
        self._write(tmp_path, ".claude/rules/style.md", "- Two.\n")
        self._write(tmp_path, ".claude/agents/reviewer.md", "- Three.\n")
        self._write(tmp_path, ".claude/settings.json", "{}\n")
        self._write(tmp_path, ".claude/hooks/format.py", "x = 1\n")
        adapter = ClaudeCodeAdapter()
        files: List[Path] = ClaudeCodeInstructionReader().files(tmp_path, adapter.instruction_files(tmp_path))
        names = sorted(path.relative_to(tmp_path).as_posix() for path in files)
        assert names == [".claude/agents/reviewer.md", ".claude/rules/style.md", "CLAUDE.md"]

    def test_the_reader_gives_its_setting_reader(self) -> None:
        assert isinstance(ClaudeCodeInstructionReader().setting_reader(), ClaudeCodeSettingReader)
