from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentUnavailable
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class TestHeadlessUnavailable:
    CURSOR_OWN_FILES = 9

    def test_a_missing_executable_is_reported_with_the_fix(
        self, missing_adapter: AiToolAdapter, tool_case: Dict[str, str], record_path: Path, worktree_folder: Path
    ) -> None:
        request = AgentRunRequestBuilder().build("K01", AgentKind.IMPLEMENTER, "Do the work.", str(worktree_folder), 60)

        with pytest.raises(SEAgentUnavailable) as raised:
            asyncio.run(AgentRunFactory(missing_adapter, request).create().execute())

        assert tool_case["display"] in str(raised.value)
        assert f"Install {tool_case['display']} and sign in." in str(raised.value)
        assert not record_path.exists()

    def test_cursor_without_its_agent_still_lists_its_files(
        self, harness_config: HarnessConfig, tmp_path: Path
    ) -> None:
        adapter = CursorAdapter(executable=str(tmp_path / "nowhere" / "grok"))

        files = adapter.files(harness_config, AiToolScope.PROJECT)

        packed = [*adapter.agent_files(AiToolScope.PROJECT), *adapter.skill_files(AiToolScope.PROJECT)]
        commands = adapter.command_files(AiToolScope.PROJECT)
        assert packed
        assert len(files) == self.CURSOR_OWN_FILES + len(packed) + len(commands)
