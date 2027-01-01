from __future__ import annotations

# Standard library imports
import asyncio
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.exception import SEAdapterHeadlessUnavailable, SEAdapterOutputUnreadable
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.catalog.enums import ReasoningLevel


def a_request(worktree: Path, tier: AgentTier, tools: List[AgentTool]) -> AgentRequest:
    return AgentRequest(
        task_id="K03",
        tier=tier,
        prompt="Write the tests.",
        worktree=str(worktree),
        timeout_s=60,
        tools=tools,
    )


class TestGeminiAdapterHeadless:
    MODELS = {
        AgentTier.STRONG: "gemini-2.5-pro",
        AgentTier.MID: "gemini-2.5-flash",
        AgentTier.LIGHT: "gemini-2.5-flash-lite",
    }

    @pytest.mark.parametrize("tier", list(AgentTier))
    def test_each_tier_gives_its_model(self, tier: AgentTier) -> None:
        assert GeminiAdapter().model_for_tier(tier) == self.MODELS[tier]

    @pytest.mark.parametrize("tier", list(AgentTier))
    def test_each_tier_gives_the_prompt_command_line(
        self, tier: AgentTier, stand_in_executable: str, tmp_path: Path
    ) -> None:
        adapter = GeminiAdapter(executable=stand_in_executable)
        request = a_request(tmp_path, tier, [AgentTool.READ, AgentTool.SEARCH])

        command = adapter.headless_command(request)

        assert command.arguments == [
            shutil.which(stand_in_executable),
            "-p",
            request.prompt,
            "--model",
            self.MODELS[tier],
            "--output-format",
            "json",
            "--allowed-tools",
            "read_file,read_many_files,list_directory,glob,search_file_content",
        ]
        assert command.environment == []
        assert command.working_folder == request.worktree
        assert command.stdin_text == ""

    @pytest.mark.parametrize("level", list(ReasoningLevel))
    def test_a_reasoning_level_and_a_turn_limit_change_no_argument(
        self, level: ReasoningLevel, stand_in_executable: str, tmp_path: Path
    ) -> None:
        adapter = GeminiAdapter(executable=stand_in_executable)
        plain = a_request(tmp_path, AgentTier.MID, [AgentTool.READ])
        asking = AgentRequest(
            task_id="K03",
            tier=AgentTier.MID,
            prompt="Write the tests.",
            worktree=str(tmp_path),
            timeout_s=60,
            tools=[AgentTool.READ],
            reasoning=level,
            max_turns=5,
        )

        assert adapter.headless_command(asking).arguments == adapter.headless_command(plain).arguments

    def test_a_request_with_a_reasoning_level_and_a_turn_limit_names_both_lacks(self, tmp_path: Path) -> None:
        request = AgentRequest(
            task_id="K03",
            tier=AgentTier.MID,
            prompt="Write the tests.",
            worktree=str(tmp_path),
            timeout_s=60,
            reasoning=ReasoningLevel.HIGH,
            max_turns=5,
        )

        lacks = GeminiAdapter().lacks_for(request)

        assert [lack.capability for lack in lacks] == [AdapterCapability.REASONING_LEVELS, AdapterCapability.TURN_LIMIT]

    def test_a_request_with_neither_has_no_lacks(self, agent_request: AgentRequest) -> None:
        assert GeminiAdapter().lacks_for(agent_request) == []

    def test_the_editing_agent_gets_every_tool_name_in_request_order(
        self, stand_in_executable: str, tmp_path: Path
    ) -> None:
        adapter = GeminiAdapter(executable=stand_in_executable)
        tools = list(AgentTool)
        expected = ",".join(name for tool in tools for name in GeminiAdapter.TOOL_NAMES[tool])

        command = adapter.headless_command(a_request(tmp_path, AgentTier.MID, tools))

        assert command.arguments[command.arguments.index("--allowed-tools") + 1] == expected
        assert command.environment == []

    def test_empty_tools_leave_the_allowed_tools_option_out(self, stand_in_executable: str, tmp_path: Path) -> None:
        adapter = GeminiAdapter(executable=stand_in_executable)

        command = adapter.headless_command(a_request(tmp_path, AgentTier.MID, []))

        assert "--allowed-tools" not in command.arguments
        assert command.arguments[-2:] == ["--output-format", "json"]

    def test_an_installed_executable_is_available_with_its_version(self, stand_in_executable: str) -> None:
        completed = subprocess.run(
            [sys.executable, "--version"], capture_output=True, text=True, check=True, timeout=10
        )
        expected = next(line.strip() for line in completed.stdout.splitlines() if line.strip())

        availability = asyncio.run(GeminiAdapter(executable=stand_in_executable).check_available())

        assert availability.installed is True
        assert availability.headless is True
        assert availability.version == expected

    def test_a_missing_executable_is_reported_as_not_installed(self, missing_executable: str) -> None:
        availability = asyncio.run(GeminiAdapter(executable=missing_executable).check_available())

        assert availability.installed is False

    def test_a_missing_executable_refuses_the_headless_command(
        self, missing_executable: str, agent_request: AgentRequest
    ) -> None:
        adapter = GeminiAdapter(executable=missing_executable)

        with pytest.raises(SEAdapterHeadlessUnavailable) as raised:
            adapter.headless_command(agent_request)

        assert raised.value.adapter_id == "gemini"
        assert "Gemini CLI" in str(raised.value)

    def test_a_valid_json_envelope_gives_the_text_and_the_tokens(self) -> None:
        stdout = json.dumps({"response": "Done.", "stats": {"models": {"gemini-2.5-flash": {"tokens": {"total": 7}}}}})

        output = GeminiAdapter().read_output(stdout, "", 0)

        assert output.text == "Done."
        assert output.model_dump()["tokens"] == {"gemini-2.5-flash": 7}

    def test_a_malformed_output_is_unreadable(self) -> None:
        with pytest.raises(SEAdapterOutputUnreadable) as raised:
            GeminiAdapter().read_output("not json", "", 0)

        assert raised.value.adapter_id == "gemini"
