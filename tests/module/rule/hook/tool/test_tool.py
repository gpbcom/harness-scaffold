from __future__ import annotations

import logging

import pytest

from hscaffold.module.rule.hook.tool.tool import HookToolLookup


class TestHookToolLookup:
    def test_the_default_tool_is_claude_code(self) -> None:
        assert HookToolLookup.DEFAULT_TOOL == "claude-code"

    def test_the_older_name_claude_is_an_alias_of_claude_code(self) -> None:
        assert HookToolLookup.ALIASES == {"claude": "claude-code"}

    @pytest.mark.parametrize("tool_id", ["claude-code", "codex", "gemini", "cursor"])
    def test_each_tool_with_hooks_gives_its_own_mapping(self, tool_id: str) -> None:
        mapping = HookToolLookup().find(tool_id)

        assert mapping is not None
        assert tool_id == mapping.TOOL_ID

    def test_the_older_name_claude_gives_the_mapping_of_claude_code(self) -> None:
        mapping = HookToolLookup().find("claude")

        assert mapping is not None
        assert mapping.TOOL_ID == "claude-code"

    @pytest.mark.parametrize("tool_id", ["nope", "antigravity", ""])
    def test_an_unknown_tool_or_one_without_a_mapping_is_not_found(self, tool_id: str) -> None:
        assert HookToolLookup().find(tool_id) is None

    @pytest.mark.parametrize("tool_id", ["codex", "claude"])
    def test_mapping_gives_the_tool_that_is_asked_for_without_a_warning(
        self, tool_id: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.WARNING):
            mapping = HookToolLookup().mapping(tool_id)

        assert HookToolLookup.ALIASES.get(tool_id, tool_id) == mapping.TOOL_ID
        assert caplog.records == []

    @pytest.mark.parametrize("tool_id", ["nope", "antigravity"])
    def test_mapping_falls_back_to_claude_code_with_a_warning(
        self, tool_id: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.WARNING):
            mapping = HookToolLookup().mapping(tool_id)

        assert mapping.TOOL_ID == "claude-code"
        assert [record.levelno for record in caplog.records] == [logging.WARNING]
