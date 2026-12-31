from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.claude.rule.layout import ClaudeCodeRuleLayout
from hscaffold.extension.adapter.ai.codex.rule.layout import CodexRuleLayout
from hscaffold.extension.adapter.ai.common.rule.layout import AgentsMdRuleLayout
from hscaffold.extension.adapter.ai.layout import RuleLayout
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind


class TestRuleLayoutCap:
    def _layout(self, name: str) -> Optional[RuleLayout]:
        layout: Optional[RuleLayout] = Registry().get(RegistryKind.AI_TOOL, name)().rule_layout()
        return layout

    @pytest.mark.parametrize("constant", ["SESSION_CAP_BYTES", "INSTRUCTION_LINES_MAX"])
    def test_a_layout_declares_no_cap_and_no_line_limit_by_default(self, constant: str) -> None:
        assert getattr(RuleLayout, constant) is None

    def test_the_codex_layout_caps_a_session_at_32768_bytes(self) -> None:
        assert CodexRuleLayout.SESSION_CAP_BYTES == 32768

    def test_the_codex_layout_never_cuts_the_rules_to_its_cap(self) -> None:
        assert CodexRuleLayout.BYTES_MAX is None

    def test_the_codex_layout_asks_for_no_line_limit(self) -> None:
        assert CodexRuleLayout.INSTRUCTION_LINES_MAX is None

    def test_the_claude_code_layout_limits_an_instruction_file_to_200_lines(self) -> None:
        assert ClaudeCodeRuleLayout.INSTRUCTION_LINES_MAX == 200

    def test_the_claude_code_layout_declares_no_session_cap(self) -> None:
        assert ClaudeCodeRuleLayout.SESSION_CAP_BYTES is None

    @pytest.mark.parametrize("constant", ["SESSION_CAP_BYTES", "INSTRUCTION_LINES_MAX"])
    def test_the_common_layer_layout_declares_no_cap_and_no_line_limit(self, constant: str) -> None:
        assert getattr(AgentsMdRuleLayout, constant) is None

    @pytest.mark.parametrize("name", [name for name in Registry().names(RegistryKind.AI_TOOL) if name != "codex"])
    def test_only_codex_declares_a_session_cap(self, name: str) -> None:
        layout = self._layout(name)

        assert layout is None or layout.SESSION_CAP_BYTES is None

    @pytest.mark.parametrize("name", [name for name in Registry().names(RegistryKind.AI_TOOL) if name != "claude-code"])
    def test_only_claude_code_asks_for_a_line_limit(self, name: str) -> None:
        layout = self._layout(name)

        assert layout is None or layout.INSTRUCTION_LINES_MAX is None
