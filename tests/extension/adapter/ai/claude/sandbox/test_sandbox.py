from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.claude.sandbox.sandbox import ClaudeCodeSandbox
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.exception import SEAdapterHeadlessUnavailable
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.run.sandbox.sandbox import SandboxPolicy

LINUX = ("bwrap", "socat")
MACOS = ("sandbox-exec",)
READ_ONLY = [AgentTool.READ, AgentTool.SEARCH]
WRITING = [AgentTool.READ, AgentTool.EDIT]
HOSTS_SETTINGS = (
    '{"sandbox":{"allowUnsandboxedCommands":false,"enabled":true,'
    '"network":{"allowedDomains":["github.com","pypi.org"]}}}'
)
NO_HOSTS_SETTINGS = '{"sandbox":{"allowUnsandboxedCommands":false,"enabled":true,"network":{"allowedDomains":[]}}}'
SANDBOX_ON = '{"sandbox": {"enabled": true}}'
SANDBOX_OFF = '{"sandbox": {"enabled": false}}'


def a_sandbox(folder: Path, platform: str = "linux", programs: Tuple[str, ...] = LINUX) -> ClaudeCodeSandbox:
    search_path = folder / "bin"
    search_path.mkdir(exist_ok=True)
    for name in programs:
        program = search_path / name
        program.touch()
        program.chmod(0o755)
    return ClaudeCodeSandbox(platform=platform, search_path=str(search_path))


def a_request(tools: List[AgentTool], sandbox: Optional[SandboxPolicy] = None) -> AgentRequest:
    return AgentRequest(
        task_id="K01",
        tier=AgentTier.MID,
        prompt="Write the tests.",
        worktree="/work",
        timeout_s=60,
        tools=tools,
        sandbox=sandbox,
    )


def a_settings_file(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class TestClaudeCodeSandbox:
    @pytest.mark.parametrize("tool", [AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL])
    def test_a_request_with_a_writing_tool_writes(self, tool: AgentTool, tmp_path: Path) -> None:
        assert a_sandbox(tmp_path).writes(a_request([AgentTool.READ, tool])) is True

    def test_a_request_with_read_and_search_only_does_not_write(self, tmp_path: Path) -> None:
        assert a_sandbox(tmp_path).writes(a_request(READ_ONLY)) is False

    @pytest.mark.parametrize(
        ("platform", "programs", "available"),
        [
            ("linux", LINUX, True),
            ("linux", ("bwrap",), False),
            ("linux", ("socat",), False),
            ("linux", (), False),
            ("darwin", MACOS, True),
            ("darwin", LINUX, False),
            ("win32", LINUX + MACOS, False),
        ],
    )
    def test_the_sandbox_is_available_only_where_its_programs_are(
        self, platform: str, programs: Tuple[str, ...], available: bool, tmp_path: Path
    ) -> None:
        assert a_sandbox(tmp_path, platform, programs).available() is available

    def test_the_settings_turn_the_sandbox_on_and_allow_the_hosts_of_the_policy(self, tmp_path: Path) -> None:
        request = a_request(WRITING, SandboxPolicy(hosts=["github.com", "pypi.org"], required=False))

        assert a_sandbox(tmp_path).settings(request) == HOSTS_SETTINGS

    def test_the_settings_of_a_request_without_a_policy_allow_no_host(self, tmp_path: Path) -> None:
        assert a_sandbox(tmp_path).settings(a_request(WRITING)) == NO_HOSTS_SETTINGS

    def test_a_writing_request_is_started_with_the_settings(self, tmp_path: Path) -> None:
        assert a_sandbox(tmp_path).arguments(a_request(WRITING)) == ["--settings", NO_HOSTS_SETTINGS]

    def test_a_read_only_request_is_started_with_no_argument(self, tmp_path: Path) -> None:
        assert a_sandbox(tmp_path).arguments(a_request(READ_ONLY)) == []

    def test_an_unavailable_sandbox_gives_no_argument(self, tmp_path: Path) -> None:
        assert a_sandbox(tmp_path, programs=()).arguments(a_request(WRITING)) == []

    def test_the_lack_is_the_tool_limits_capability(self, tmp_path: Path) -> None:
        lack = a_sandbox(tmp_path).lack()

        assert lack.capability == AdapterCapability.TOOL_LIMITS
        assert lack.replacement == ClaudeCodeSandbox.LACK_REPLACEMENT
        assert lack.message == ClaudeCodeSandbox.LACK_MESSAGE

    def test_a_writing_request_without_a_sandbox_lacks_the_tool_limits(self, tmp_path: Path) -> None:
        lacks = a_sandbox(tmp_path, programs=()).lacks_for(a_request(WRITING))

        assert [lack.capability for lack in lacks] == [AdapterCapability.TOOL_LIMITS]

    @pytest.mark.parametrize(("tools", "programs"), [(READ_ONLY, ()), (WRITING, LINUX)])
    def test_a_request_that_needs_no_replacement_lacks_nothing(
        self, tools: List[AgentTool], programs: Tuple[str, ...], tmp_path: Path
    ) -> None:
        assert a_sandbox(tmp_path, programs=programs).lacks_for(a_request(tools)) == []

    def test_a_writing_request_that_requires_a_missing_sandbox_is_refused(self, tmp_path: Path) -> None:
        request = a_request(WRITING, SandboxPolicy(hosts=[], required=True))

        with pytest.raises(SEAdapterHeadlessUnavailable) as error:
            a_sandbox(tmp_path, "win32").check(request)

        assert error.value.adapter_id == "claude-code"

    @pytest.mark.parametrize(
        ("tools", "required", "programs"),
        [
            (READ_ONLY, True, ()),
            (WRITING, False, ()),
            (WRITING, None, ()),
            (WRITING, True, LINUX),
        ],
    )
    def test_any_other_request_is_not_refused(
        self, tools: List[AgentTool], required: Optional[bool], programs: Tuple[str, ...], tmp_path: Path
    ) -> None:
        policy = None if required is None else SandboxPolicy(hosts=[], required=required)

        a_sandbox(tmp_path, programs=programs).check(a_request(tools, policy))

    @pytest.mark.parametrize(
        ("user", "local", "on"),
        [
            (SANDBOX_ON, None, True),
            (SANDBOX_OFF, None, False),
            (SANDBOX_ON, SANDBOX_OFF, False),
            (SANDBOX_OFF, SANDBOX_ON, True),
            (SANDBOX_ON, "{}", True),
            (None, SANDBOX_ON, True),
            (None, None, False),
        ],
    )
    def test_the_persons_sessions_follow_the_last_file_that_sets_the_sandbox(
        self, user: Optional[str], local: Optional[str], on: bool, tmp_path: Path
    ) -> None:
        home, project = tmp_path / "home", tmp_path / "project"
        if user is not None:
            a_settings_file(home / ".claude/settings.json", user)
        if local is not None:
            a_settings_file(project / ".claude/settings.local.json", local)

        assert a_sandbox(tmp_path).interactive_on(project, home) is on

    def test_an_invalid_settings_file_sets_nothing_and_is_warned_about(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        home, project = tmp_path / "home", tmp_path / "project"
        a_settings_file(home / ".claude/settings.json", SANDBOX_ON)
        a_settings_file(project / ".claude/settings.local.json", "{not json")

        with caplog.at_level(logging.WARNING):
            on = a_sandbox(tmp_path).interactive_on(project, home)

        assert on is True
        assert logging.WARNING in [record.levelno for record in caplog.records]

    def test_reading_the_settings_never_writes_a_file(self, tmp_path: Path) -> None:
        home, project = tmp_path / "home", tmp_path / "project"
        a_settings_file(home / ".claude/settings.json", SANDBOX_OFF)
        project.mkdir()

        a_sandbox(tmp_path).interactive_on(project, home)

        assert (home / ".claude/settings.json").read_text(encoding="utf-8") == SANDBOX_OFF
        assert list(project.iterdir()) == []
