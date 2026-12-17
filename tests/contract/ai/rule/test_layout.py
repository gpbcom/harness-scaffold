from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.claude.rule.layout import ClaudeCodeRuleLayout
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.codex.rule.layout import CodexRuleLayout
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.cursor.rule.layout import CursorRuleLayout
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.gemini.rule.layout import GeminiRuleLayout
from hscaffold.extension.adapter.ai.layout import RuleLayout
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig


class TestRuleLayouts:
    LAYOUTS = pytest.mark.parametrize(
        ("layout_class", "adapter_type", "path"),
        [
            (ClaudeCodeRuleLayout, ClaudeCodeAdapter, ".claude/rules/index.md"),
            (CodexRuleLayout, CodexAdapter, "AGENTS.md"),
            (GeminiRuleLayout, GeminiAdapter, "GEMINI.md"),
            (CursorRuleLayout, CursorAdapter, ".cursor/rules/index.mdc"),
        ],
        ids=["ClaudeCodeRuleLayout", "CodexRuleLayout", "GeminiRuleLayout", "CursorRuleLayout"],
    )

    def a_block(self, layout: RuleLayout, text: str = "- **rule** A rule.") -> str:
        return f"{layout.START_MARKER}\n## Rules\n\n{text}\n{layout.END_MARKER}\n"

    @LAYOUTS
    def test_the_tool_id_is_the_id_of_the_adapter(
        self, layout_class: Type[RuleLayout], adapter_type: Type[AiToolAdapter], path: str
    ) -> None:
        assert layout_class.TOOL_ID == adapter_type.ID

    @LAYOUTS
    def test_the_path_is_the_expected_one_and_stays_inside_the_root(
        self, layout_class: Type[RuleLayout], adapter_type: Type[AiToolAdapter], path: str
    ) -> None:
        assert path == layout_class.PATH
        assert not path.startswith("/")
        assert "\\" not in path
        assert ".." not in path.split("/")

    @LAYOUTS
    def test_the_path_is_a_managed_file_or_below_a_folder_of_the_tool(
        self,
        layout_class: Type[RuleLayout],
        adapter_type: Type[AiToolAdapter],
        path: str,
        harness_config: HarnessConfig,
    ) -> None:
        adapter = adapter_type()
        files = [spec.path for spec in adapter.files(harness_config, AiToolScope.PROJECT)]
        folders = [folder.rstrip("/") for folder in adapter.tool_folders(AiToolScope.PROJECT)]

        assert path in files or any(path.startswith(folder + "/") for folder in folders)

    @LAYOUTS
    def test_a_new_file_holds_the_block_once(
        self, layout_class: Type[RuleLayout], adapter_type: Type[AiToolAdapter], path: str
    ) -> None:
        layout = layout_class()
        block = self.a_block(layout)

        assert layout.place(None, block).count(block) == 1

    @LAYOUTS
    def test_an_existing_text_is_kept_and_the_block_held_once(
        self, layout_class: Type[RuleLayout], adapter_type: Type[AiToolAdapter], path: str
    ) -> None:
        layout = layout_class()
        block = self.a_block(layout)

        placed = layout.place("# Mine\n\nMy text.\n", block)

        assert placed.startswith("# Mine\n\nMy text.\n")
        assert placed.count(block) == 1

    @LAYOUTS
    def test_placing_twice_equals_placing_once(
        self, layout_class: Type[RuleLayout], adapter_type: Type[AiToolAdapter], path: str
    ) -> None:
        layout = layout_class()
        block = self.a_block(layout)

        for existing in (None, "# Mine\n"):
            once = layout.place(existing, block)
            assert layout.place(once, block) == once

    @LAYOUTS
    def test_a_changed_block_replaces_the_old_one_and_keeps_the_rest(
        self, layout_class: Type[RuleLayout], adapter_type: Type[AiToolAdapter], path: str
    ) -> None:
        layout = layout_class()
        old = layout.place("# Mine\n", self.a_block(layout, "- **old** Old."))

        placed = layout.place(old, self.a_block(layout, "- **new** New."))

        assert "- **old** Old." not in placed
        assert placed.count("- **new** New.") == 1
        assert placed.startswith("# Mine\n")

    @LAYOUTS
    def test_a_short_text_fits(
        self, layout_class: Type[RuleLayout], adapter_type: Type[AiToolAdapter], path: str
    ) -> None:
        assert layout_class().fits("short") is True

    def test_the_cursor_frame_starts_with_the_always_apply_front_matter(self) -> None:
        layout = CursorRuleLayout()
        block = self.a_block(layout)

        placed = layout.place(None, block)

        assert placed.startswith("---\n")
        assert "alwaysApply: true\n" in placed.split("---\n")[1]
        assert placed.endswith(block)

    @LAYOUTS
    def test_the_adapter_gives_its_own_layout(
        self, layout_class: Type[RuleLayout], adapter_type: Type[AiToolAdapter], path: str
    ) -> None:
        layout = adapter_type().rule_layout()

        assert type(layout) is layout_class
