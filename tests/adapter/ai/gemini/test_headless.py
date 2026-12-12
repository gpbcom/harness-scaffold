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
from hscaffold.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.model.ai.exception import SEAdapterHeadlessUnavailable, SEAdapterOutputUnreadable
from hscaffold.model.run.agent.enums import AgentTier, AgentTool
from hscaffold.model.run.agent.request.request import AgentRequest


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
    @pytest.mark.parametrize("tier", list(AgentTier))
    def test_each_tier_gives_its_model(self, tier: AgentTier) -> None:
        assert GeminiAdapter().model_for_tier(tier) == GeminiAdapter.TIER_MODELS[tier]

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
            GeminiAdapter.TIER_MODELS[tier],
            "--output-format",
            "json",
            "--allowed-tools",
            "read_file,read_many_files,list_directory,glob,search_file_content",
        ]
        assert command.environment == {}
        assert command.working_folder == request.worktree
        assert command.stdin_text == ""

    def test_the_editing_agent_gets_every_tool_name_in_request_order(
        self, stand_in_executable: str, tmp_path: Path
    ) -> None:
        adapter = GeminiAdapter(executable=stand_in_executable)
        tools = list(AgentTool)
        expected = ",".join(name for tool in tools for name in GeminiAdapter.TOOL_NAMES[tool])

        command = adapter.headless_command(a_request(tmp_path, AgentTier.MID, tools))

        assert command.arguments[command.arguments.index("--allowed-tools") + 1] == expected
        assert command.environment == {}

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
        assert output.tokens == {"gemini-2.5-flash": 7}

    def test_a_malformed_output_is_unreadable(self) -> None:
        with pytest.raises(SEAdapterOutputUnreadable) as raised:
            GeminiAdapter().read_output("not json", "", 0)

        assert raised.value.adapter_id == "gemini"
