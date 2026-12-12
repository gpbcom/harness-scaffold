from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.adapters.ai.ai_tool import AiToolAdapter
from hscaffold.adapters.ai.cursor.cursor import CursorAdapter
from hscaffold.models.agent_runs.enums import AgentKind
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.orchestrator.agent_runs.agent_run import AgentRunner
from hscaffold.orchestrator.agent_runs.agent_run_request import AgentRunRequestBuilder
from hscaffold.orchestrator.agent_runs.exceptions import SEAgentUnavailable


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
