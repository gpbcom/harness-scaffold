from __future__ import annotations

# First-party imports
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.extension.adapter.ai.antigravity.instruction.reader import AntigravityInstructionReader
from hscaffold.extension.adapter.ai.antigravity.instruction.setting import AntigravitySettingReader
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind


class TestAntigravityInstructionReader:
    def test_the_tool_id_is_the_adapters_id(self) -> None:
        assert AntigravityInstructionReader.TOOL_ID == AntigravityAdapter.ID == "antigravity"

    def test_only_markdown_files_are_instruction_files(self) -> None:
        assert AntigravityInstructionReader.FILE_SUFFIXES == (".md",)

    def test_the_adapter_gives_its_own_reader(self) -> None:
        assert isinstance(AntigravityAdapter().instruction_reader(), AntigravityInstructionReader)

    def test_an_at_include_is_not_followed(self) -> None:
        assert AntigravityInstructionReader.INCLUDE_PATTERN is None
        assert AntigravityInstructionReader().includes("@AGENT.md\n") == []

    def test_a_bullet_of_agents_md_gives_one_rule_with_its_line(self) -> None:
        found = AntigravityInstructionReader().split("AGENTS.md", "# Rules\n\n- Keep functions small.\n")

        assert [(item.kind, item.line_start, item.line_end) for item in found] == [(InstructionKind.RULE, 3, 3)]
        assert found[0].read_by == "antigravity"
        assert found[0].path == "AGENTS.md"

    def test_the_setting_reader_is_the_tools_own(self) -> None:
        assert isinstance(AntigravityInstructionReader().setting_reader(), AntigravitySettingReader)
