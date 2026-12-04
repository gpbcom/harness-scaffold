from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.models.config.ai_tools.enums import AiToolId, AiToolScope


class TestEnums:
    def test_ai_tool_id_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in AiToolId] == [
            ("CLAUDE_CODE", "claude-code"),
            ("CODEX", "codex"),
            ("GEMINI", "gemini"),
            ("CURSOR", "cursor"),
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
