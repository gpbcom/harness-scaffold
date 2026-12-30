from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import ClassVar, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.lifecycle.own.folder.folder import ToolFolderSet
from tests.module.lifecycle.fixed_lookup import FixedLookup


class TestToolFolderSet:
    CLAUDE_EXCEPTIONS: ClassVar[List[str]] = [".claude/settings.local.json", ".claude/worktrees/"]

    def _config(self, *tools: str, scope: str = "project") -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["fake"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": tool, "scope": scope} for tool in tools],
            }
        )

    def test_claude_code_owns_its_folder_at_project_scope(self) -> None:
        config = self._config("claude-code")

        assert ToolFolderSet().folders(config, AiToolScope.PROJECT) == [".claude"]
        assert ToolFolderSet().exceptions(config, AiToolScope.PROJECT) == self.CLAUDE_EXCEPTIONS

    def test_the_folders_of_every_chosen_tool_are_listed_in_order(self) -> None:
        config = self._config("claude-code", "codex", "cursor")

        assert ToolFolderSet().folders(config, AiToolScope.PROJECT) == [".claude", ".codex", ".cursor", ".grok"]
        assert ToolFolderSet().exceptions(config, AiToolScope.PROJECT) == self.CLAUDE_EXCEPTIONS

    def test_a_folder_or_exception_two_adapters_share_is_listed_once(self, tmp_path: Path) -> None:
        lookup = FixedLookup({"claude-code": ClaudeCodeAdapter(), "codex": ClaudeCodeAdapter()}, tmp_path)
        folder_set = ToolFolderSet(lookup=lookup)
        config = self._config("claude-code", "codex")

        assert folder_set.folders(config, AiToolScope.PROJECT) == [".claude"]
        assert folder_set.exceptions(config, AiToolScope.PROJECT) == self.CLAUDE_EXCEPTIONS

    def test_a_tool_of_another_scope_gives_nothing(self) -> None:
        config = self._config("claude-code")

        assert ToolFolderSet().folders(config, AiToolScope.GLOBAL) == []
        assert ToolFolderSet().exceptions(config, AiToolScope.GLOBAL) == []

    def test_an_adapter_that_does_not_declare_the_scope_gives_nothing_and_is_logged(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        config = self._config("agents-md", "claude-code", scope="global")
        folder_set = ToolFolderSet(logger=logging.getLogger("tests.tool-folder-set"))

        with caplog.at_level(logging.DEBUG, logger="tests.tool-folder-set"):
            folders = folder_set.folders(config, AiToolScope.GLOBAL)
            exceptions = folder_set.exceptions(config, AiToolScope.GLOBAL)

        assert folders == []
        assert exceptions == []
        assert any(
            record.name == "tests.tool-folder-set" and record.levelno == logging.DEBUG for record in caplog.records
        )
