from __future__ import annotations

# Standard library imports
import asyncio
import json
import subprocess
import sys
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.adapter.ai.claude.code import ClaudeCodeAdapter
from hscaffold.model.ai.exception import SEAdapterHeadlessUnavailable
from hscaffold.model.run.agent.enums import AgentTier, AgentTool
from hscaffold.model.run.agent.request.request import AgentRequest

STAND_IN_SOURCE = """
import json
import sys

print(json.dumps({
    "type": "result",
    "is_error": False,
    "result": json.dumps({"argv": sys.argv[1:], "stdin": sys.stdin.read()}),
}))
"""


def a_request(worktree: Path, tier: AgentTier, tools: List[AgentTool]) -> AgentRequest:
    return AgentRequest(
        task_id="K01",
        tier=tier,
        prompt="Write the tests.",
        worktree=str(worktree),
        timeout_s=60,
        tools=tools,
    )


def a_stand_in_script(folder: Path) -> Path:
    script = folder / "claude"
    script.write_text(f"#!{sys.executable}\n{STAND_IN_SOURCE}", encoding="utf-8")
    script.chmod(0o755)
    return script


class TestClaudeCodeAdapterHeadless:
    @pytest.mark.parametrize(
        ("tier", "model"),
        [(AgentTier.STRONG, "opus"), (AgentTier.MID, "sonnet"), (AgentTier.LIGHT, "haiku")],
    )
    def test_each_tier_gives_its_model(self, tier: AgentTier, model: str) -> None:
        assert ClaudeCodeAdapter().model_for_tier(tier) == model

    def test_a_strong_request_with_read_and_search_gives_the_expected_arguments(
        self, stand_in_executable: str, tmp_path: Path
    ) -> None:
        adapter = ClaudeCodeAdapter(executable=stand_in_executable)
        request = a_request(tmp_path, AgentTier.STRONG, [AgentTool.READ, AgentTool.SEARCH])

        command = adapter.headless_command(request)

        assert command.arguments[1:] == [
            "-p",
            "--model",
            "opus",
            "--output-format",
            "json",
            "--allowedTools",
            "Read,Grep,Glob",
        ]
        assert Path(command.arguments[0]).name == Path(stand_in_executable).name
        assert command.environment == {}
        assert command.working_folder == str(tmp_path)
        assert command.stdin_text == "Write the tests."

    def test_the_editing_agent_gets_every_tool(self, stand_in_executable: str, tmp_path: Path) -> None:
        adapter = ClaudeCodeAdapter(executable=stand_in_executable)
        request = a_request(tmp_path, AgentTier.MID, list(AgentTool))

        command = adapter.headless_command(request)

        assert command.arguments[-2:] == ["--allowedTools", "Read,Grep,Glob,Edit,Write,Bash"]

    def test_a_request_with_no_tools_has_no_allowed_tools(self, stand_in_executable: str, tmp_path: Path) -> None:
        adapter = ClaudeCodeAdapter(executable=stand_in_executable)

        command = adapter.headless_command(a_request(tmp_path, AgentTier.LIGHT, []))

        assert "--allowedTools" not in command.arguments
        assert command.arguments[1:] == ["-p", "--model", "haiku", "--output-format", "json"]

    @pytest.mark.skipif(sys.platform == "win32", reason="The stand-in executable is a script.")
    def test_the_stand_in_executable_receives_the_arguments_and_the_prompt(self, tmp_path: Path) -> None:
        script = a_stand_in_script(tmp_path)
        worktree = tmp_path / "work"
        worktree.mkdir()
        adapter = ClaudeCodeAdapter(executable=str(script))
        request = a_request(worktree, AgentTier.STRONG, [AgentTool.READ, AgentTool.SEARCH])

        command = adapter.headless_command(request)
        completed = subprocess.run(
            command.arguments,
            input=command.stdin_text,
            cwd=command.working_folder,
            capture_output=True,
            text=True,
            check=False,
        )
        output = adapter.read_output(completed.stdout, completed.stderr, completed.returncode)

        received = json.loads(output.text)
        assert received["argv"] == [
            "-p",
            "--model",
            "opus",
            "--output-format",
            "json",
            "--allowedTools",
            "Read,Grep,Glob",
        ]
        assert received["stdin"] == "Write the tests."

    def test_a_missing_executable_is_reported_as_not_installed(self, missing_executable: str) -> None:
        availability = asyncio.run(ClaudeCodeAdapter(executable=missing_executable).check_available())

        assert availability.installed is False
        assert availability.version is None
        assert availability.headless is False

    def test_a_missing_executable_refuses_the_headless_command(
        self, missing_executable: str, agent_request: AgentRequest
    ) -> None:
        adapter = ClaudeCodeAdapter(executable=missing_executable)

        with pytest.raises(SEAdapterHeadlessUnavailable) as raised:
            adapter.headless_command(agent_request)

        assert "Claude Code" in str(raised.value)
        assert "Install Claude Code" in str(raised.value)

    def test_an_installed_executable_is_available_with_its_version(self, stand_in_executable: str) -> None:
        availability = asyncio.run(ClaudeCodeAdapter(executable=stand_in_executable).check_available())

        assert availability.installed is True
        assert availability.headless is True
        assert availability.version
