from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.gemini.instruction.reader import GeminiInstructionReader
from hscaffold.extension.adapter.ai.gemini.instruction.setting import GeminiSettingReader
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind


class TestGeminiInstructionReader:
    def _write(self, root: Path, name: str, text: str) -> Path:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_the_tool_id_is_the_adapters_id(self) -> None:
        assert GeminiInstructionReader.TOOL_ID == GeminiAdapter.ID == "gemini"

    def test_the_adapter_gives_its_own_reader(self) -> None:
        assert isinstance(GeminiAdapter().instruction_reader(), GeminiInstructionReader)

    @pytest.mark.parametrize("name", ["GEMINI.md"])
    def test_three_bullets_give_three_rules_read_by_the_tool(self, name: str) -> None:
        text = "- Keep functions small.\n- Avoid global state.\n- Write tests first.\n"
        found = GeminiInstructionReader().split(name, text)
        assert [item.kind for item in found] == [InstructionKind.RULE] * 3
        assert [(item.line_start, item.line_end) for item in found] == [(1, 1), (2, 2), (3, 3)]
        assert {item.read_by for item in found} == {"gemini"}

    def test_an_at_include_is_one_include_with_its_target(self) -> None:
        found = GeminiInstructionReader().includes("@./docs/style.md\n")
        assert [(item.line, item.target) for item in found] == [(1, "./docs/style.md")]

    def test_the_reader_gives_its_setting_reader(self) -> None:
        assert isinstance(GeminiInstructionReader().setting_reader(), GeminiSettingReader)
