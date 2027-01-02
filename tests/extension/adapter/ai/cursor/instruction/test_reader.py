from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.cursor.instruction.reader import CursorInstructionReader
from hscaffold.extension.adapter.ai.cursor.instruction.setting import CursorSettingReader
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind


class TestCursorInstructionReader:
    def _write(self, root: Path, name: str, text: str) -> Path:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_the_tool_id_is_the_adapters_id(self) -> None:
        assert CursorInstructionReader.TOOL_ID == CursorAdapter.ID == "cursor"

    def test_the_adapter_gives_its_own_reader(self) -> None:
        assert isinstance(CursorAdapter().instruction_reader(), CursorInstructionReader)

    @pytest.mark.parametrize("name", ["AGENTS.md"])
    def test_three_bullets_give_three_rules_read_by_the_tool(self, name: str) -> None:
        text = "- Keep functions small.\n- Avoid global state.\n- Write tests first.\n"
        found = CursorInstructionReader().split(name, text)
        assert [item.kind for item in found] == [InstructionKind.RULE] * 3
        assert [(item.line_start, item.line_end) for item in found] == [(1, 1), (2, 2), (3, 3)]
        assert {item.read_by for item in found} == {"cursor"}

    def test_a_rule_file_after_its_front_matter_gives_two_rules(self) -> None:
        text = "---\ndescription: Style\nalwaysApply: true\n---\n- Prefer small functions.\n- Avoid global state.\n"
        found = CursorInstructionReader().split(".cursor/rules/style.mdc", text)
        assert [item.kind for item in found] == [InstructionKind.RULE] * 2
        assert [item.line_start for item in found] == [5, 6]

    def test_the_files_keep_the_mdc_rule_files(self, tmp_path: Path) -> None:
        self._write(tmp_path, ".cursor/rules/style.mdc", "- One.\n")
        self._write(tmp_path, ".cursor/rules/notes.md", "- Two.\n")
        self._write(tmp_path, ".cursor/mcp.json", "{}\n")
        adapter = CursorAdapter()
        files: List[Path] = CursorInstructionReader().files(tmp_path, adapter.instruction_files(tmp_path))
        names = {path.name for path in files}
        assert "style.mdc" in names
        assert "mcp.json" not in names

    def test_an_at_include_gives_no_include(self) -> None:
        assert CursorInstructionReader().includes("@AGENT.md\n") == []

    def test_the_reader_gives_its_setting_reader(self) -> None:
        assert isinstance(CursorInstructionReader().setting_reader(), CursorSettingReader)
