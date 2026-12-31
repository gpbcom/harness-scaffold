from __future__ import annotations

# Standard library imports
import asyncio
import logging
import shutil
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.availability.availability import ToolAvailability
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.exception import SEAdapterHeadlessUnavailable
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.catalog.enums import ReasoningLevel


class TestCursorAdapterHeadless:
    def test_an_installed_executable_is_available_without_a_version(self, stand_in_executable: str) -> None:
        adapter = CursorAdapter(executable=stand_in_executable)

        assert asyncio.run(adapter.check_available()) == ToolAvailability(installed=True, version=None, headless=True)

    def test_a_missing_executable_is_reported_and_raises_nothing(self, missing_executable: str) -> None:
        availability = asyncio.run(CursorAdapter(executable=missing_executable).check_available())

        assert availability.installed is False
        assert availability.headless is False

    @pytest.mark.parametrize("tier", list(AgentTier))
    @pytest.mark.parametrize("tools", [[AgentTool.READ, AgentTool.SEARCH], list(AgentTool)])
    def test_the_command_is_the_executable_with_the_p_option_and_the_prompt_on_stdin(
        self, stand_in_executable: str, tmp_path: Path, tier: AgentTier, tools: List[AgentTool]
    ) -> None:
        request = AgentRequest(
            task_id="K01", tier=tier, prompt="Do the work.", tools=tools, worktree=str(tmp_path), timeout_s=60
        )

        command = CursorAdapter(executable=stand_in_executable).headless_command(request)

        assert command.arguments == [shutil.which(stand_in_executable), "-p"]
        assert command.environment == {}
        assert command.working_folder == request.worktree
        assert command.stdin_text == request.prompt
        assert [argument for argument in command.arguments if argument.startswith("-")] == ["-p"]
        assert "default" not in command.arguments

    @pytest.mark.parametrize("level", list(ReasoningLevel))
    def test_a_reasoning_level_and_a_turn_limit_leave_the_command_unchanged(
        self, level: ReasoningLevel, stand_in_executable: str, tmp_path: Path
    ) -> None:
        adapter = CursorAdapter(executable=stand_in_executable)
        plain = AgentRequest(
            task_id="K01", tier=AgentTier.MID, prompt="Do the work.", worktree=str(tmp_path), timeout_s=60
        )
        asking = AgentRequest(
            task_id="K01",
            tier=AgentTier.MID,
            prompt="Do the work.",
            worktree=str(tmp_path),
            timeout_s=60,
            reasoning=level,
            max_turns=5,
        )

        assert adapter.headless_command(asking) == adapter.headless_command(plain)

    def test_a_request_with_a_reasoning_level_and_a_turn_limit_names_both_lacks(self, tmp_path: Path) -> None:
        request = AgentRequest(
            task_id="K01",
            tier=AgentTier.MID,
            prompt="Do the work.",
            worktree=str(tmp_path),
            timeout_s=60,
            reasoning=ReasoningLevel.LOW,
            max_turns=3,
        )

        lacks = CursorAdapter().lacks_for(request)

        assert [lack.capability for lack in lacks] == [AdapterCapability.REASONING_LEVELS, AdapterCapability.TURN_LIMIT]

    def test_a_request_with_neither_has_no_lacks(self, agent_request: AgentRequest) -> None:
        assert CursorAdapter().lacks_for(agent_request) == []

    def test_a_missing_executable_refuses_a_headless_command_and_logs_an_error(
        self, missing_executable: str, agent_request: AgentRequest, caplog: pytest.LogCaptureFixture
    ) -> None:
        adapter = CursorAdapter(executable=missing_executable)

        with caplog.at_level(logging.DEBUG), pytest.raises(SEAdapterHeadlessUnavailable) as raised:
            adapter.headless_command(agent_request)

        assert raised.value.adapter_id == "cursor"
        assert "Cursor" in str(raised.value)
        assert any(record.levelno == logging.ERROR for record in caplog.records)

    def test_a_missing_executable_still_lists_every_file(
        self, missing_executable: str, harness_config: HarnessConfig
    ) -> None:
        specs = CursorAdapter(executable=missing_executable).files(harness_config, AiToolScope.PROJECT)
        paths = [spec.path for spec in specs]

        adapter = CursorAdapter()
        shared = [
            *adapter.agent_files(AiToolScope.PROJECT),
            *adapter.skill_files(AiToolScope.PROJECT),
            *adapter.command_files(AiToolScope.PROJECT),
        ]
        assert len(specs) == 9 + len(shared)
        assert "AGENTS.md" in paths
        assert any(path.startswith(".cursor/") for path in paths)
        assert any(path.startswith(".grok/") for path in paths)

    def test_the_prompt_is_never_logged(
        self,
        stand_in_executable: str,
        missing_executable: str,
        agent_request: AgentRequest,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        with caplog.at_level(logging.DEBUG):
            CursorAdapter(executable=stand_in_executable).headless_command(agent_request)
            with pytest.raises(SEAdapterHeadlessUnavailable):
                CursorAdapter(executable=missing_executable).headless_command(agent_request)

        assert agent_request.prompt not in caplog.text

    def test_cursor_lacks_output_schemas_tiers_tool_limits_rate_limit_levels_turns_skill_invocation_and_desktop(
        self,
    ) -> None:
        lacking = {lack.capability for lack in CursorAdapter().lacks()}

        assert lacking == {
            AdapterCapability.STRUCTURED_OUTPUT,
            AdapterCapability.TIERS,
            AdapterCapability.TOOL_LIMITS,
            AdapterCapability.RATE_LIMIT_ANSWER,
            AdapterCapability.REASONING_LEVELS,
            AdapterCapability.TURN_LIMIT,
            AdapterCapability.SKILL_INVOCATION,
            AdapterCapability.PLUGIN_BUNDLE,
            AdapterCapability.MCP_CLIENT,
            AdapterCapability.NOTIFY,
            AdapterCapability.SCHEDULED_RUN,
            AdapterCapability.CONVERSATION,
        }
