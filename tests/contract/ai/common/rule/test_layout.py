from __future__ import annotations

# First-party imports
from hscaffold.extension.adapter.ai.common.md import AgentsMdAdapter
from hscaffold.extension.adapter.ai.common.rule.layout import AgentsMdRuleLayout


class TestAgentsMdRuleLayout:
    def a_block(self, layout: AgentsMdRuleLayout, text: str = "- **rule** A rule.") -> str:
        return f"{layout.START_MARKER}\n## Rules\n\n{text}\n{layout.END_MARKER}\n"

    def test_the_tool_id_is_the_id_of_the_adapter(self) -> None:
        assert AgentsMdRuleLayout.TOOL_ID == AgentsMdAdapter.ID

    def test_the_path_is_the_instructions_file(self) -> None:
        assert AgentsMdRuleLayout.PATH == "AGENTS.md"

    def test_the_limit_is_twelve_thousand_bytes(self) -> None:
        assert AgentsMdRuleLayout.BYTES_MAX == 12000

    def test_a_new_file_holds_the_block_once(self) -> None:
        layout = AgentsMdRuleLayout()
        block = self.a_block(layout)

        assert layout.place(None, block).count(block) == 1

    def test_an_existing_text_is_kept(self) -> None:
        layout = AgentsMdRuleLayout()

        placed = layout.place("# Mine\n\nMy text.\n", self.a_block(layout))

        assert placed.startswith("# Mine\n\nMy text.\n")

    def test_placing_twice_equals_placing_once(self) -> None:
        layout = AgentsMdRuleLayout()
        block = self.a_block(layout)

        for existing in (None, "# Mine\n"):
            once = layout.place(existing, block)
            assert layout.place(once, block) == once

    def test_a_text_of_twelve_thousand_bytes_fits(self) -> None:
        assert AgentsMdRuleLayout().fits("a" * 12000) is True

    def test_a_text_of_twelve_thousand_and_one_bytes_does_not_fit(self) -> None:
        assert AgentsMdRuleLayout().fits("a" * 12001) is False

    def test_the_bytes_are_counted_in_utf_8(self) -> None:
        layout = AgentsMdRuleLayout()

        assert layout.fits("é" * 6000) is True
        assert layout.fits("é" * 6001) is False

    def test_the_adapter_gives_its_own_layout(self) -> None:
        assert type(AgentsMdAdapter().rule_layout()) is AgentsMdRuleLayout
