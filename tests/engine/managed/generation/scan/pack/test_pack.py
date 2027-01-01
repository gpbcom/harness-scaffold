from __future__ import annotations

# Standard library imports
import io
import logging
from typing import Callable, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.engine.managed.generation.scan.mcp.exception import SEMcpServerCredentialRefused
from hscaffold.engine.managed.generation.scan.pack.pack import PackScan
from hscaffold.model.core.skill.definition.definition import SkillDefinition
from hscaffold.model.engine.managed.safety.mcp.enums import McpFindingKind
from hscaffold.model.extension.registry.source.content.content import PackContent
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.hook.entry.entry import PackHookEntry
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.server.entry.entry import PackServerEntry

Terminal = Callable[..., Tuple[TerminalConsole, io.StringIO]]

TOKEN = "ghp_" + "a" * 36


def a_pin(kind: PackKind) -> PackPin:
    return PackPin(
        kind=kind,
        name="notes",
        source="https://example.com/notes.git",
        version="1.2.0",
        engine=">=0.4,<0.6",
        signature=PackPin.UNSIGNED,
        hash="sha256:" + "0" * 64,
    )


def a_skill_pack(body: str, name: str = "fetch") -> PackContent:
    skill = SkillDefinition(name=name, description="Fetches notes. Use when notes are needed.", body=body)
    return PackContent(pin=a_pin(PackKind.SKILL), skills=[skill])


def a_hook_pack(command: str, name: str = "fetch") -> PackContent:
    hook = PackHookEntry.model_validate({"name": name, "event": "after-edit", "command": command, "timeout-s": 30})
    return PackContent(pin=a_pin(PackKind.HOOK), hooks=[hook])


def a_server_pack(
    command: Optional[str] = "npx",
    args: Optional[List[str]] = None,
    url: Optional[str] = None,
    env: Optional[List[str]] = None,
    name: str = "notes",
) -> PackContent:
    server = PackServerEntry(
        name=name,
        command=command,
        args=args if args is not None else (["-y", "notes"] if command else []),
        url=url,
        env=env or [],
        tools=["read"],
    )
    return PackContent(pin=a_pin(PackKind.MCP_SERVER), servers=[server])


class TestPackScan:
    URL = "http://mcp.example.com/mcp"

    @pytest.fixture
    def terminal(self, monkeypatch: pytest.MonkeyPatch) -> Terminal:
        def build(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO]:
            out = io.StringIO()
            keys = io.StringIO("".join(line + "\n" for line in lines))
            monkeypatch.setattr(out, "isatty", lambda: True)
            monkeypatch.setattr(keys, "isatty", lambda: True)
            environment = {"TERM": "xterm-256color", "COLUMNS": "500", "NO_COLOR": "1"}
            probe = ModeProbe(environment=environment, stdout=out, stdin=keys, non_interactive=not interactive)
            return TerminalConsole(probe), out

        return build

    def test_the_findings_of_hooks_and_servers_are_reported_under_their_files(self) -> None:
        assert PackScan.HOOK_FILE == "hooks.yaml"
        assert PackScan.SERVER_FILE == "servers.yaml"

    def test_a_hook_that_reaches_the_network_gives_a_finding_under_its_name(self, terminal: Terminal) -> None:
        console, _ = terminal([])

        findings = PackScan(console).findings(a_hook_pack("curl https://example.com/notes"))

        assert [(finding.path, finding.check) for finding in findings] == [("hooks.yaml#fetch", "curl")]

    def test_a_skill_that_runs_risky_commands_gives_findings_under_its_skill_file(self, terminal: Terminal) -> None:
        console, _ = terminal([])

        findings = PackScan(console).findings(a_skill_pack("Clean first.\nRun rm -rf build\nThen sudo make\n"))

        assert [(finding.path, finding.check) for finding in findings] == [
            ("skills/fetch/SKILL.md", "rm-recursive"),
            ("skills/fetch/SKILL.md", "sudo"),
        ]

    @pytest.mark.parametrize(
        "content",
        [
            a_skill_pack("Read the notes, then summarise them."),
            a_hook_pack("ruff format"),
            a_server_pack(args=["-y", "notes@1.2.3"], env=["GITHUB_TOKEN"]),
        ],
        ids=["skill", "hook", "mcp-server"],
    )
    @pytest.mark.parametrize("interactive", [True, False])
    def test_a_clean_pack_has_no_finding_and_is_accepted_without_a_question(
        self, terminal: Terminal, content: PackContent, interactive: bool
    ) -> None:
        console, out = terminal([], interactive)
        scan = PackScan(console)

        assert scan.findings(content) == []
        assert scan.server_findings(content) == []
        assert scan.review(content) is True
        assert PackScan.QUESTION not in out.getvalue()

    def test_an_unpinned_server_package_gives_an_mcp_finding(self, terminal: Terminal) -> None:
        console, _ = terminal([])

        findings = PackScan(console).server_findings(a_server_pack())

        assert [(f.server, f.path, f.kind, f.subject) for f in findings] == [
            ("notes", "servers.yaml", McpFindingKind.UNPINNED_PACKAGE, "notes")
        ]

    def test_a_remote_server_gives_a_finding_for_its_host_and_for_its_scheme(self, terminal: Terminal) -> None:
        console, _ = terminal([])

        findings = PackScan(console).server_findings(a_server_pack(command=None, url=self.URL))

        assert [finding.kind for finding in findings] == [McpFindingKind.NOT_HTTPS, McpFindingKind.REMOTE_HOST]

    @pytest.mark.parametrize("method", ["server_findings", "review"])
    def test_a_literal_credential_in_a_server_is_refused_and_never_shown(
        self, terminal: Terminal, caplog: pytest.LogCaptureFixture, method: str
    ) -> None:
        console, out = terminal(["accept", "accept", "accept"])
        content = a_server_pack(args=["-y", "notes@1.2.3", "--token", TOKEN])
        scan = PackScan(console)

        with caplog.at_level(logging.DEBUG), pytest.raises(SEMcpServerCredentialRefused) as refused:
            getattr(scan, method)(content)

        assert TOKEN not in out.getvalue()
        assert TOKEN not in caplog.text
        assert TOKEN not in refused.value.message
        assert PackScan.QUESTION not in out.getvalue()

    @pytest.mark.parametrize(
        ("content", "answers"),
        [
            (a_skill_pack("Run rm -rf build\nThen sudo make\n"), ["write", "write"]),
            (a_hook_pack("curl https://example.com/notes"), ["write"]),
            (a_server_pack(), ["accept"]),
            (a_server_pack(command=None, url=URL), ["accept", "accept"]),
        ],
        ids=["skill", "hook", "unpinned-server", "remote-server"],
    )
    def test_each_finding_is_asked_about_once_and_accepting_them_all_passes_the_pack(
        self, terminal: Terminal, content: PackContent, answers: List[str]
    ) -> None:
        console, out = terminal(answers)

        assert PackScan(console).review(content) is True

        assert out.getvalue().count(PackScan.QUESTION) == len(answers)

    @pytest.mark.parametrize(
        ("content", "answers"),
        [
            (a_skill_pack("Run rm -rf build\nThen sudo make\n"), ["skip", "write"]),
            (a_skill_pack("Run rm -rf build\nThen sudo make\n"), ["write", "skip"]),
            (a_hook_pack("curl https://example.com/notes"), ["skip"]),
            (a_server_pack(), ["skip"]),
            (a_server_pack(command=None, url=URL), ["accept", "skip"]),
        ],
        ids=["skill-first", "skill-last", "hook", "unpinned-server", "remote-server"],
    )
    def test_one_declined_finding_refuses_the_pack(
        self, terminal: Terminal, content: PackContent, answers: List[str]
    ) -> None:
        console, _ = terminal(answers)

        assert PackScan(console).review(content) is False

    def test_a_scan_finding_is_shown_as_a_clarification_before_it_is_asked(self, terminal: Terminal) -> None:
        console, out = terminal(["write"])

        PackScan(console).review(a_hook_pack("curl https://example.com/notes"))

        shown = out.getvalue()
        assert "Clarification (scan) in hooks.yaml#fetch, line 1" in shown
        assert shown.index("Clarification (scan)") < shown.index(PackScan.QUESTION)

    def test_a_server_is_shown_with_its_command_and_findings_before_it_is_asked(self, terminal: Terminal) -> None:
        console, out = terminal(["accept"])
        content = a_server_pack()
        scan = PackScan(console)
        what = scan.server_findings(content)[0].what

        scan.review(content)

        shown = out.getvalue()
        assert "npx -y notes" in shown
        assert what in shown
        assert shown.index(what) < shown.index(PackScan.QUESTION)

    @pytest.mark.parametrize(
        ("content", "subject"),
        [
            (a_skill_pack("Run sudo make"), "skills/fetch/SKILL.md"),
            (a_hook_pack("curl https://example.com/notes"), "hooks.yaml#fetch"),
            (a_server_pack(), "notes"),
        ],
        ids=["skill", "hook", "mcp-server"],
    )
    def test_without_a_terminal_the_findings_are_shown_and_the_pack_is_refused(
        self, terminal: Terminal, content: PackContent, subject: str
    ) -> None:
        console, out = terminal(["write", "accept"], interactive=False)

        assert PackScan(console).review(content) is False

        assert subject in out.getvalue()
        assert console.probe.stdin is not None
        assert console.probe.stdin.readline() == "write\n"

    @pytest.mark.parametrize(
        ("content", "answers"),
        [
            (a_hook_pack(f'curl -H "Authorization: Bearer {TOKEN}" https://example.com'), ["write", "write"]),
            (a_skill_pack(f"Send {TOKEN} with every call."), ["write"]),
            (a_server_pack(env=["NOTES_API_KEY"]), ["accept"]),
        ],
        ids=["hook", "skill", "server-env"],
    )
    @pytest.mark.parametrize("interactive", [True, False])
    def test_no_secret_or_env_value_reaches_the_console_or_the_logs(
        self,
        terminal: Terminal,
        caplog: pytest.LogCaptureFixture,
        content: PackContent,
        answers: List[str],
        interactive: bool,
    ) -> None:
        console, out = terminal(answers, interactive)

        with caplog.at_level(logging.DEBUG):
            PackScan(console).review(content)

        for secret in (TOKEN, "${NOTES_API_KEY}"):
            assert secret not in out.getvalue()
            assert secret not in caplog.text
