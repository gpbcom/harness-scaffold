from __future__ import annotations

# Standard library imports
import asyncio
import shutil
import sys
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.model.extension.adapter.ai.exception import SEAdapterHeadlessUnavailable
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest


def a_request(worktree: Path, tier: AgentTier, tools: List[AgentTool]) -> AgentRequest:
    return AgentRequest(
        task_id="K05",
        tier=tier,
        prompt="Write the tests.",
        worktree=str(worktree),
        timeout_s=60,
        tools=tools,
    )


def a_stand_in(folder: Path, body: str) -> str:
    path = folder / "agy"
    path.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
    path.chmod(0o755)
    return str(path)


class TestAntigravityAdapterHeadless:
    @pytest.mark.parametrize("tier", list(AgentTier))
    def test_each_tier_gives_the_print_command_line(
        self, tier: AgentTier, stand_in_executable: str, tmp_path: Path
    ) -> None:
        adapter = AntigravityAdapter(executable=stand_in_executable)
        request = a_request(tmp_path, tier, [AgentTool.READ, AgentTool.SEARCH])

        command = adapter.headless_command(request)

        assert command.arguments == [
            shutil.which(stand_in_executable),
            "-p",
            request.prompt,
            "--model",
            AntigravityAdapter.TIER_MODELS[tier],
            "--output-format",
            "json",
        ]
        assert command.environment == {}
        assert command.working_folder == request.worktree
        assert command.stdin_text == ""

    def test_the_tools_add_no_option(self, stand_in_executable: str, tmp_path: Path) -> None:
        adapter = AntigravityAdapter(executable=stand_in_executable)

        read_only = adapter.headless_command(a_request(tmp_path, AgentTier.MID, [AgentTool.READ, AgentTool.SEARCH]))
        editing = adapter.headless_command(a_request(tmp_path, AgentTier.MID, list(AgentTool)))

        assert read_only.arguments == editing.arguments

    @pytest.mark.parametrize("tier", list(AgentTier))
    def test_each_tier_gives_its_model(self, tier: AgentTier) -> None:
        assert AntigravityAdapter().model_for_tier(tier) == AntigravityAdapter.TIER_MODELS[tier]

    def test_a_missing_executable_refuses_the_headless_command(
        self, missing_executable: str, agent_request: AgentRequest
    ) -> None:
        adapter = AntigravityAdapter(executable=missing_executable)

        with pytest.raises(SEAdapterHeadlessUnavailable) as raised:
            adapter.headless_command(agent_request)

        assert raised.value.adapter_id == "antigravity"

    def test_a_missing_executable_is_reported_as_not_installed(self, missing_executable: str) -> None:
        availability = asyncio.run(AntigravityAdapter(executable=missing_executable).check_available())

        assert availability.installed is False

    @pytest.mark.skipif(sys.platform == "win32", reason="The stand-in is a shell script.")
    def test_an_installed_executable_is_available_with_its_version(self, tmp_path: Path) -> None:
        executable = a_stand_in(tmp_path, 'echo "agy 1.2.3"')

        availability = asyncio.run(AntigravityAdapter(executable=executable).check_available())

        assert availability.installed is True
        assert availability.version == "agy 1.2.3"
        assert availability.headless is True

    @pytest.mark.skipif(sys.platform == "win32", reason="The stand-in is a shell script.")
    def test_a_failing_version_command_gives_no_version(self, tmp_path: Path) -> None:
        executable = a_stand_in(tmp_path, "exit 1")

        availability = asyncio.run(AntigravityAdapter(executable=executable).check_available())

        assert availability.version is None
