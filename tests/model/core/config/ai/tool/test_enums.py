from __future__ import annotations

# Standard library imports
from enum import StrEnum

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.ai.tool.enums import AiToolId, AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig


class TestEnums:
    def test_ai_tool_id_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in AiToolId] == [
            ("CLAUDE_CODE", "claude-code"),
            ("CODEX", "codex"),
            ("GEMINI", "gemini"),
            ("CURSOR", "cursor"),
            ("ANTIGRAVITY", "antigravity"),
            ("OPENCODE", "opencode"),
            ("AGENTS_MD", "agents-md"),
        ]

    def test_ai_tool_scope_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in AiToolScope] == [
            ("PROJECT", "project"),
            ("GLOBAL", "global"),
        ]

    def test_both_enums_are_string_enums(self) -> None:
        assert issubclass(AiToolId, StrEnum)
        assert issubclass(AiToolScope, StrEnum)

    def test_ai_tool_id_values_are_unique(self) -> None:
        values = [member.value for member in AiToolId]
        assert len(values) == len(set(values))

    def test_ai_tool_scope_values_are_unique(self) -> None:
        values = [member.value for member in AiToolScope]
        assert len(values) == len(set(values))

    @pytest.mark.parametrize("scope", ["project", "global"])
    def test_harness_yaml_may_name_antigravity_at_both_scopes(self, scope: str) -> None:
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "antigravity", "scope": scope}],
            }
        )
        assert config.ai_tools[0].id == AiToolId.ANTIGRAVITY

    def test_harness_yaml_may_name_the_common_layer_agents_md(self) -> None:
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "agents-md", "scope": "project"}],
            }
        )
        assert config.ai_tools[0].id == AiToolId.AGENTS_MD
