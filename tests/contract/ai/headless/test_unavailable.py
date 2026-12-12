from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.adapter.ai.tool import AiToolAdapter
from hscaffold.model.config.ai.tool.enums import AiToolScope
from hscaffold.model.config.harness.config.config import HarnessConfig
from hscaffold.model.run.agent.enums import AgentKind
from hscaffold.orchestrator.run.agent.exception import SEAgentUnavailable
from hscaffold.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.orchestrator.run.agent.run import AgentRunner


class TestHeadlessUnavailable:
    CURSOR_FILES = 15

    def test_a_missing_executable_is_reported_with_the_fix(
        self, missing_adapter: AiToolAdapter, tool_case: Dict[str, str], record_path: Path, worktree_folder: Path
    ) -> None:
        request = AgentRunRequestBuilder().build("K01", AgentKind.IMPLEMENTER, "Do the work.", str(worktree_folder), 60)

        with pytest.raises(SEAgentUnavailable) as raised:
            AgentRunner(missing_adapter).run_agent(request)

        assert tool_case["display"] in str(raised.value)
        assert f"Install {tool_case['display']} and sign in." in str(raised.value)
        assert not record_path.exists()

    def test_cursor_without_its_agent_still_lists_its_files(
        self, harness_config: HarnessConfig, tmp_path: Path
    ) -> None:
        adapter = CursorAdapter(executable=str(tmp_path / "nowhere" / "grok"))

        files = adapter.files(harness_config, AiToolScope.PROJECT)

        assert len(files) == self.CURSOR_FILES
