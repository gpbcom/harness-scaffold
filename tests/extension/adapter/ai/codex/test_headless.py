from __future__ import annotations

# Standard library imports
import asyncio
import shutil
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.exception import SEAdapterHeadlessUnavailable
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.catalog.enums import ReasoningLevel


def a_request(worktree: Path, tier: AgentTier, tools: List[AgentTool]) -> AgentRequest:
    return AgentRequest(
        task_id="K04",
        tier=tier,
        prompt="Write the tests.",
        worktree=str(worktree),
        timeout_s=60,
        tools=tools,
    )


TIER_MODELS = {
    AgentTier.STRONG: "gpt-5-codex",
    AgentTier.MID: "gpt-5",
    AgentTier.LIGHT: "gpt-5-codex-mini",
}


class TestCodexAdapterHeadless:
    @pytest.mark.parametrize("tier", list(AgentTier))
    def test_each_tier_gives_its_model(self, tier: AgentTier) -> None:
        assert CodexAdapter().model_for_tier(tier) == TIER_MODELS[tier]

    @pytest.mark.parametrize("tier", list(AgentTier))
    def test_each_tier_gives_the_exec_command_line(
        self, tier: AgentTier, stand_in_executable: str, tmp_path: Path
    ) -> None:
        adapter = CodexAdapter(executable=stand_in_executable)
        request = a_request(tmp_path, tier, [AgentTool.READ, AgentTool.SEARCH])

        command = adapter.headless_command(request)

        assert command.arguments == [
            shutil.which(stand_in_executable),
            "exec",
            "--model",
            TIER_MODELS[tier],
            "--sandbox",
            "read-only",
            "--json",
            "-",
        ]
        assert command.environment == {}
        assert command.working_folder == request.worktree
        assert command.stdin_text == request.prompt

    @pytest.mark.parametrize(
        ("tools", "sandbox"),
        [
            ([AgentTool.READ, AgentTool.SEARCH], "read-only"),
            ([AgentTool.READ, AgentTool.SEARCH, AgentTool.SHELL], "read-only"),
            ([AgentTool.READ, AgentTool.EDIT], "workspace-write"),
            ([AgentTool.READ, AgentTool.WRITE], "workspace-write"),
            (list(AgentTool), "workspace-write"),
        ],
    )
    def test_the_tools_choose_the_sandbox(
        self, tools: List[AgentTool], sandbox: str, stand_in_executable: str, tmp_path: Path
    ) -> None:
        adapter = CodexAdapter(executable=stand_in_executable)

        command = adapter.headless_command(a_request(tmp_path, AgentTier.MID, tools))

        assert command.arguments[command.arguments.index("--sandbox") + 1] == sandbox
        assert command.environment == {}

    def test_an_installed_executable_is_available_with_its_version(self, stand_in_executable: str) -> None:
        availability = asyncio.run(CodexAdapter(executable=stand_in_executable).check_available())

        assert availability.installed is True
        assert availability.headless is True
        assert availability.version

    def test_a_missing_executable_is_reported_as_not_installed(self, missing_executable: str) -> None:
        availability = asyncio.run(CodexAdapter(executable=missing_executable).check_available())

        assert availability.installed is False
        assert availability.headless is False

    def test_a_missing_executable_refuses_the_headless_command(
        self, missing_executable: str, agent_request: AgentRequest
    ) -> None:
        adapter = CodexAdapter(executable=missing_executable)

        with pytest.raises(SEAdapterHeadlessUnavailable) as raised:
            adapter.headless_command(agent_request)

        assert raised.value.adapter_id == "codex"
        assert "Codex" in str(raised.value)

    def test_a_reasoning_level_comes_just_before_the_final_dash(self, stand_in_executable: str, tmp_path: Path) -> None:
        adapter = CodexAdapter(executable=stand_in_executable)
        request = AgentRequest(
            task_id="K06",
            tier=AgentTier.MID,
            prompt="Write the tests.",
            worktree=str(tmp_path),
            timeout_s=60,
            tools=[AgentTool.READ],
            reasoning=ReasoningLevel.MEDIUM,
        )

        arguments = adapter.headless_command(request).arguments

        assert arguments[1:] == [
            "exec",
            "--model",
            "gpt-5",
            "--sandbox",
            "read-only",
            "--json",
            "-c",
            "model_reasoning_effort=medium",
            "-",
        ]

    def test_a_turn_limit_adds_no_argument_and_is_a_lack(self, stand_in_executable: str, tmp_path: Path) -> None:
        adapter = CodexAdapter(executable=stand_in_executable)
        plain = a_request(tmp_path, AgentTier.MID, [AgentTool.READ])
        limited = AgentRequest(
            task_id="K06",
            tier=AgentTier.MID,
            prompt=plain.prompt,
            worktree=str(tmp_path),
            timeout_s=60,
            tools=[AgentTool.READ],
            max_turns=5,
        )

        assert adapter.headless_command(limited).arguments == adapter.headless_command(plain).arguments
        assert [lack.capability for lack in adapter.lacks_for(limited)] == [AdapterCapability.TURN_LIMIT]

    def test_a_request_without_the_keys_gives_the_command_as_before(
        self, stand_in_executable: str, tmp_path: Path
    ) -> None:
        adapter = CodexAdapter(executable=stand_in_executable)
        request = a_request(tmp_path, AgentTier.LIGHT, [AgentTool.READ])

        arguments = adapter.headless_command(request).arguments

        assert arguments[1:] == ["exec", "--model", "gpt-5-codex-mini", "--sandbox", "read-only", "--json", "-"]
        assert adapter.lacks_for(request) == []
