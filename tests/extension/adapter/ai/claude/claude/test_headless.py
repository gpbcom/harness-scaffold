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
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.claude.sandbox.sandbox import ClaudeCodeSandbox
from hscaffold.model.extension.adapter.ai.exception import SEAdapterHeadlessUnavailable
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.catalog.enums import ReasoningLevel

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


def an_adapter(executable: str) -> ClaudeCodeAdapter:
    return ClaudeCodeAdapter(executable=executable, sandbox=ClaudeCodeSandbox(platform="win32"))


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
        adapter = an_adapter(stand_in_executable)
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
        assert command.environment == []
        assert command.working_folder == str(tmp_path)
        assert command.stdin_text == "Write the tests."

    def test_a_reasoning_level_and_a_turn_limit_come_after_the_output_format_and_before_the_tools(
        self, stand_in_executable: str, tmp_path: Path
    ) -> None:
        adapter = an_adapter(stand_in_executable)
        request = AgentRequest(
            task_id="K06",
            tier=AgentTier.STRONG,
            prompt="Write the tests.",
            worktree=str(tmp_path),
            timeout_s=60,
            tools=[AgentTool.READ],
            reasoning=ReasoningLevel.HIGH,
            max_turns=5,
        )

        arguments = adapter.headless_command(request).arguments

        assert arguments[1:] == [
            "-p",
            "--model",
            "opus",
            "--output-format",
            "json",
            "--effort",
            "high",
            "--max-turns",
            "5",
            "--allowedTools",
            "Read",
        ]

    def test_a_reasoning_level_alone_adds_only_the_effort(self, stand_in_executable: str, tmp_path: Path) -> None:
        adapter = an_adapter(stand_in_executable)
        request = AgentRequest(
            task_id="K06",
            tier=AgentTier.LIGHT,
            prompt="Go.",
            worktree=str(tmp_path),
            timeout_s=60,
            tools=[],
            reasoning=ReasoningLevel.HIGH,
        )

        arguments = adapter.headless_command(request).arguments

        assert arguments[1:] == ["-p", "--model", "haiku", "--output-format", "json", "--effort", "high"]
        assert "--max-turns" not in arguments

    def test_a_turn_limit_alone_adds_only_the_turns(self, stand_in_executable: str, tmp_path: Path) -> None:
        adapter = an_adapter(stand_in_executable)
        request = AgentRequest(
            task_id="K06",
            tier=AgentTier.LIGHT,
            prompt="Go.",
            worktree=str(tmp_path),
            timeout_s=60,
            tools=[],
            max_turns=5,
        )

        arguments = adapter.headless_command(request).arguments

        assert arguments[1:] == ["-p", "--model", "haiku", "--output-format", "json", "--max-turns", "5"]
        assert "--effort" not in arguments

    def test_a_settings_file_is_passed_after_the_turns_and_before_the_tools(
        self, stand_in_executable: str, tmp_path: Path
    ) -> None:
        adapter = an_adapter(stand_in_executable)
        request = AgentRequest(
            task_id="K06",
            tier=AgentTier.LIGHT,
            prompt="Go.",
            worktree=str(tmp_path),
            timeout_s=60,
            tools=[AgentTool.READ],
            max_turns=5,
            settings_file=".claude/ci/settings.json",
        )

        arguments = adapter.headless_command(request).arguments

        assert arguments[1:] == [
            "-p",
            "--model",
            "haiku",
            "--output-format",
            "json",
            "--max-turns",
            "5",
            "--settings",
            ".claude/ci/settings.json",
            "--allowedTools",
            "Read",
        ]

    def test_a_request_without_a_settings_file_never_loads_the_ci_settings(
        self, stand_in_executable: str, tmp_path: Path
    ) -> None:
        adapter = an_adapter(stand_in_executable)

        arguments = adapter.headless_command(a_request(tmp_path, AgentTier.MID, list(AgentTool))).arguments

        assert "--settings" not in arguments
        assert ".claude/ci/settings.json" not in arguments

    def test_the_editing_agent_gets_every_tool(self, stand_in_executable: str, tmp_path: Path) -> None:
        adapter = an_adapter(stand_in_executable)
        request = a_request(tmp_path, AgentTier.MID, list(AgentTool))

        command = adapter.headless_command(request)

        assert command.arguments[-2:] == ["--allowedTools", "Read,Grep,Glob,Edit,Write,Bash"]

    def test_a_request_with_no_tools_has_no_allowed_tools(self, stand_in_executable: str, tmp_path: Path) -> None:
        adapter = an_adapter(stand_in_executable)

        command = adapter.headless_command(a_request(tmp_path, AgentTier.LIGHT, []))

        assert "--allowedTools" not in command.arguments
        assert command.arguments[1:] == ["-p", "--model", "haiku", "--output-format", "json"]

    @pytest.mark.skipif(sys.platform == "win32", reason="The stand-in executable is a script.")
    def test_the_stand_in_executable_receives_the_arguments_and_the_prompt(self, tmp_path: Path) -> None:
        script = a_stand_in_script(tmp_path)
        worktree = tmp_path / "work"
        worktree.mkdir()
        adapter = an_adapter(str(script))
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
