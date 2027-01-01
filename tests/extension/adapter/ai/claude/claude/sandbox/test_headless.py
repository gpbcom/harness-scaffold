from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.claude.sandbox.sandbox import ClaudeCodeSandbox
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.exception import SEAdapterHeadlessUnavailable
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.run.sandbox.sandbox import SandboxPolicy


class TestClaudeCodeSandboxHeadless:
    BASE_ARGUMENTS = ["-p", "--model", "sonnet", "--output-format", "json"]
    SETTINGS = (
        '{"sandbox":{"allowUnsandboxedCommands":false,"enabled":true,'
        '"network":{"allowedDomains":["github.com","pypi.org"]}}}'
    )

    def _adapter(
        self, executable: str, tmp_path: Path, platform: str = "linux", programs: bool = True
    ) -> ClaudeCodeAdapter:
        folder = tmp_path / "programs"
        folder.mkdir()
        for name in ("bwrap", "socat") if programs else ():
            for program in (folder / name, folder / f"{name}.cmd"):
                program.write_text("#!/bin/sh\n", encoding="utf-8")
                program.chmod(0o755)
        sandbox = ClaudeCodeSandbox(platform=platform, search_path=str(folder))
        return ClaudeCodeAdapter(executable=executable, sandbox=sandbox)

    def _request(self, worktree: Path, tools: List[AgentTool], policy: Optional[SandboxPolicy] = None) -> AgentRequest:
        return AgentRequest(
            task_id="K01",
            tier=AgentTier.MID,
            prompt="Write the code.",
            worktree=str(worktree),
            timeout_s=60,
            tools=tools,
            sandbox=policy,
        )

    def _policy(self, required: bool = False) -> SandboxPolicy:
        return SandboxPolicy(hosts=["pypi.org", "github.com"], required=required)

    def test_an_adapter_built_without_a_sandbox_has_one(self) -> None:
        assert isinstance(ClaudeCodeAdapter().sandbox, ClaudeCodeSandbox)

    @pytest.mark.parametrize(
        ("tool", "name"),
        [(AgentTool.EDIT, "Edit"), (AgentTool.WRITE, "Write"), (AgentTool.SHELL, "Bash")],
    )
    def test_a_writing_run_ends_with_the_allowed_tools_then_the_sandbox_settings(
        self, stand_in_executable: str, tmp_path: Path, tool: AgentTool, name: str
    ) -> None:
        adapter = self._adapter(stand_in_executable, tmp_path)

        command = adapter.headless_command(self._request(tmp_path, [AgentTool.READ, tool], self._policy()))

        assert command.arguments[1:] == [
            *self.BASE_ARGUMENTS,
            "--allowedTools",
            f"Read,{name}",
            "--settings",
            self.SETTINGS,
        ]

    def test_the_working_folder_stays_the_request_worktree(self, stand_in_executable: str, tmp_path: Path) -> None:
        adapter = self._adapter(stand_in_executable, tmp_path)
        worktree = tmp_path / "work"

        command = adapter.headless_command(self._request(worktree, list(AgentTool), self._policy()))

        assert command.working_folder == str(worktree)
        assert command.stdin_text == "Write the code."

    @pytest.mark.parametrize("required", [False, True])
    @pytest.mark.parametrize("programs", [True, False])
    def test_a_reading_run_has_no_sandbox_settings_and_meets_no_lack(
        self, stand_in_executable: str, tmp_path: Path, programs: bool, required: bool
    ) -> None:
        adapter = self._adapter(stand_in_executable, tmp_path, programs=programs)
        request = self._request(tmp_path, [AgentTool.READ, AgentTool.SEARCH], self._policy(required))

        command = adapter.headless_command(request)

        assert command.arguments[1:] == [*self.BASE_ARGUMENTS, "--allowedTools", "Read,Grep,Glob"]
        assert adapter.lacks_for(request) == []

    @pytest.mark.parametrize(("platform", "programs"), [("linux", False), ("win32", True), ("darwin", False)])
    def test_an_unavailable_sandbox_gives_the_arguments_of_today_and_the_tool_limits_lack(
        self, stand_in_executable: str, tmp_path: Path, platform: str, programs: bool
    ) -> None:
        adapter = self._adapter(stand_in_executable, tmp_path, platform=platform, programs=programs)
        request = self._request(tmp_path, [AgentTool.READ, AgentTool.EDIT], self._policy())

        command = adapter.headless_command(request)

        assert command.arguments[1:] == [*self.BASE_ARGUMENTS, "--allowedTools", "Read,Edit"]
        assert adapter.lacks_for(request) == [adapter.sandbox.lack()]
        assert [lack.capability for lack in adapter.lacks_for(request)] == [AdapterCapability.TOOL_LIMITS]

    def test_an_available_sandbox_adds_no_lack(self, stand_in_executable: str, tmp_path: Path) -> None:
        adapter = self._adapter(stand_in_executable, tmp_path)

        assert adapter.lacks_for(self._request(tmp_path, list(AgentTool), self._policy(required=True))) == []

    def test_the_lacks_of_the_tool_do_not_depend_on_the_sandbox(self, stand_in_executable: str, tmp_path: Path) -> None:
        adapter = self._adapter(stand_in_executable, tmp_path, programs=False)

        assert AdapterCapability.TOOL_LIMITS not in [lack.capability for lack in adapter.lacks()]

    def test_a_required_sandbox_that_cannot_run_refuses_the_command(
        self, stand_in_executable: str, tmp_path: Path
    ) -> None:
        adapter = self._adapter(stand_in_executable, tmp_path, programs=False)
        request = self._request(tmp_path, [AgentTool.EDIT], self._policy(required=True))

        with pytest.raises(SEAdapterHeadlessUnavailable):
            adapter.headless_command(request)

    def test_a_required_sandbox_that_can_run_gives_the_settings(self, stand_in_executable: str, tmp_path: Path) -> None:
        adapter = self._adapter(stand_in_executable, tmp_path)

        command = adapter.headless_command(self._request(tmp_path, [AgentTool.SHELL], self._policy(required=True)))

        assert command.arguments[-2:] == ["--settings", self.SETTINGS]
