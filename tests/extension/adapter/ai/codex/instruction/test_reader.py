from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.codex.instruction.reader import CodexInstructionReader
from hscaffold.extension.adapter.ai.codex.instruction.setting import CodexSettingReader
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind


class TestCodexInstructionReader:
    def _write(self, root: Path, name: str, text: str) -> Path:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_the_tool_id_is_the_adapters_id(self) -> None:
        assert CodexInstructionReader.TOOL_ID == CodexAdapter.ID == "codex"

    def test_the_adapter_gives_its_own_reader(self) -> None:
        assert isinstance(CodexAdapter().instruction_reader(), CodexInstructionReader)

    @pytest.mark.parametrize("name", ["AGENTS.md"])
    def test_three_bullets_give_three_rules_read_by_the_tool(self, name: str) -> None:
        text = "- Keep functions small.\n- Avoid global state.\n- Write tests first.\n"
        found = CodexInstructionReader().split(name, text)
        assert [item.kind for item in found] == [InstructionKind.RULE] * 3
        assert [(item.line_start, item.line_end) for item in found] == [(1, 1), (2, 2), (3, 3)]
        assert {item.read_by for item in found} == {"codex"}

    def test_an_at_include_gives_no_include(self) -> None:
        assert CodexInstructionReader().includes("@AGENT.md\n") == []

    def test_the_codex_folder_markdown_files_are_expanded(self, tmp_path: Path) -> None:
        self._write(tmp_path, "AGENTS.md", "- One.\n")
        self._write(tmp_path, ".codex/rules/style.md", "- Two.\n")
        self._write(tmp_path, ".codex/config.toml", "a = 1\n")
        files: List[Path] = CodexInstructionReader().files(tmp_path, [tmp_path / ".codex"])
        assert [path.relative_to(tmp_path).as_posix() for path in files] == [".codex/rules/style.md"]

    def test_the_reader_gives_its_setting_reader(self) -> None:
        assert isinstance(CodexInstructionReader().setting_reader(), CodexSettingReader)
