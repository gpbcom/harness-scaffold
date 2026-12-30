from __future__ import annotations

# Standard library imports
import io
import logging
from pathlib import Path
from typing import Callable, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.engine.managed.generation.scan.mcp.answer.answer import McpAnswerFile
from hscaffold.engine.managed.generation.scan.mcp.exception import SEMcpServerCredentialRefused
from hscaffold.engine.managed.generation.scan.mcp.mcp import McpServerCheck
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.safety.mcp.enums import McpAnswer, McpFindingKind
from hscaffold.model.engine.managed.safety.mcp.server.server import McpServer

Terminal = Callable[..., Tuple[TerminalConsole, io.StringIO]]
Batch = List[Tuple[ManagedFile, bytes]]

TOKEN = "ghp_" + "a" * 36


class TestMcpServerReview:
    PATH = ".mcp.json"
    UNPINNED = {"command": "npx", "args": ["-y", "notes"]}
    PINNED = {"command": "npx", "args": ["-y", "notes@1.2.3"]}
    HTTP = {"url": "http://mcp.example.com/mcp"}

    def batch(self, text: str) -> Batch:
        files = [(self.PATH, text), ("CLAUDE.md", "# Instructions\n")]
        return [
            (ManagedFile(path=path, tool="claude-code", kind=ManagedFileKind.PERMISSIONS, template="t"), body.encode())
            for path, body in files
        ]

    def warnings(self, console: TerminalConsole, out: io.StringIO) -> List[str]:
        badge = console.theme.badge(LineKind.WARNING, console.probe.is_plain())
        return [line for line in out.getvalue().splitlines() if badge in line]

    def test_every_servers_exact_command_or_address_is_printed(
        self, terminal: Terminal, mcp_json: Callable[..., str], tmp_path: Path
    ) -> None:
        console, out = terminal(["accept", "accept", "accept", "yes"])
        files = self.batch(mcp_json(local=self.UNPINNED, remote=self.HTTP))

        kept = McpServerCheck(console).review(tmp_path, files)

        assert kept == files
        assert "npx -y notes" in out.getvalue()
        assert "http://mcp.example.com/mcp" in out.getvalue()

    def test_each_finding_is_asked_then_the_write_is_confirmed_and_the_answers_recorded(
        self, terminal: Terminal, mcp_json: Callable[..., str], tmp_path: Path
    ) -> None:
        console, out = terminal(["accept", "accept", "yes"])

        McpServerCheck(console).review(tmp_path, self.batch(mcp_json(remote=self.HTTP)))

        shown = out.getvalue()
        assert shown.count("Your answer") == 2
        assert shown.index("Your answer") < shown.index("Write these MCP servers?")
        records = McpAnswerFile().read(tmp_path)
        assert [(r.server, r.path, r.kind, r.answer) for r in records] == [
            ("remote", self.PATH, McpFindingKind.NOT_HTTPS, McpAnswer.ACCEPT),
            ("remote", self.PATH, McpFindingKind.REMOTE_HOST, McpAnswer.ACCEPT),
        ]

    def test_a_skipped_finding_leaves_its_file_out_and_keeps_the_others(
        self, terminal: Terminal, mcp_json: Callable[..., str], tmp_path: Path
    ) -> None:
        console, _ = terminal(["skip", "yes"])
        files = self.batch(mcp_json(local=self.UNPINNED))

        assert McpServerCheck(console).review(tmp_path, files) == files[1:]
        assert [r.answer for r in McpAnswerFile().read(tmp_path)] == [McpAnswer.SKIP]

    @pytest.mark.parametrize("answer", ["no", ""])
    def test_a_write_that_is_not_confirmed_leaves_the_file_out(
        self, terminal: Terminal, mcp_json: Callable[..., str], tmp_path: Path, answer: str
    ) -> None:
        console, _ = terminal(["accept", answer])
        files = self.batch(mcp_json(local=self.UNPINNED))

        assert McpServerCheck(console).review(tmp_path, files) == files[1:]

    def test_a_server_with_no_finding_is_still_confirmed_before_it_is_written(
        self, terminal: Terminal, mcp_json: Callable[..., str], tmp_path: Path
    ) -> None:
        console, out = terminal(["no"])
        files = self.batch(mcp_json(local=self.PINNED))

        assert McpServerCheck(console).review(tmp_path, files) == files[1:]
        assert "Your answer" not in out.getvalue()

    def test_a_batch_without_servers_is_returned_as_it_is_and_nothing_is_asked(
        self, terminal: Terminal, tmp_path: Path
    ) -> None:
        console, out = terminal([])
        files = self.batch("{}")

        assert McpServerCheck(console).review(tmp_path, files) == files
        assert out.getvalue() == ""

    @pytest.mark.parametrize(("answer", "left_out"), [("accept", False), ("skip", True)])
    def test_a_recorded_answer_for_an_unchanged_entry_is_not_asked_again(
        self, terminal: Terminal, mcp_json: Callable[..., str], tmp_path: Path, answer: str, left_out: bool
    ) -> None:
        files = self.batch(mcp_json(local=self.UNPINNED))
        first, _ = terminal([answer, "yes"])
        McpServerCheck(first).review(tmp_path, files)
        second, out = terminal(["yes"])

        kept = McpServerCheck(second).review(tmp_path, files)

        assert kept == (files[1:] if left_out else files)
        assert "Your answer" not in out.getvalue()

    def test_a_changed_entry_is_asked_anew(
        self, terminal: Terminal, mcp_json: Callable[..., str], tmp_path: Path
    ) -> None:
        first, _ = terminal(["accept", "yes"])
        McpServerCheck(first).review(tmp_path, self.batch(mcp_json(local=self.UNPINNED)))
        second, out = terminal(["accept", "yes"])
        changed = {"command": "npx", "args": ["-y", "notes", "--verbose"]}

        McpServerCheck(second).review(tmp_path, self.batch(mcp_json(local=changed)))

        assert out.getvalue().count("Your answer") == 1

    @pytest.mark.parametrize("interactive", [True, False])
    @pytest.mark.parametrize(
        "entry",
        [
            {"command": "server", "env": {"GITHUB_TOKEN": TOKEN}},
            {"url": "https://mcp.example.com/mcp", "headers": {"Authorization": f"Bearer {TOKEN}"}},
        ],
    )
    def test_a_credential_is_refused_before_anything_is_returned(
        self,
        terminal: Terminal,
        mcp_json: Callable[..., str],
        tmp_path: Path,
        caplog: pytest.LogCaptureFixture,
        entry: JsonValue,
        interactive: bool,
    ) -> None:
        console, out = terminal(["accept", "accept", "yes"], interactive)

        with caplog.at_level(logging.DEBUG), pytest.raises(SEMcpServerCredentialRefused) as refused:
            McpServerCheck(console).review(tmp_path, self.batch(mcp_json(local=entry)))

        assert TOKEN not in out.getvalue()
        assert TOKEN not in caplog.text
        assert TOKEN not in refused.value.message
        assert "Write these MCP servers?" not in out.getvalue()

    def test_without_a_terminal_each_unanswered_finding_is_warned_and_the_file_left_out(
        self, terminal: Terminal, mcp_json: Callable[..., str], tmp_path: Path
    ) -> None:
        console, out = terminal(["accept"], interactive=False)
        files = self.batch(mcp_json(remote=self.HTTP))

        kept = McpServerCheck(console).review(tmp_path, files)

        assert kept == files[1:]
        assert len(self.warnings(console, out)) == 2
        assert "http://mcp.example.com/mcp" in out.getvalue()
        assert console.probe.stdin is not None
        assert console.probe.stdin.readline() == "accept\n"
        assert McpAnswerFile().read(tmp_path) == []

    def test_without_a_terminal_an_accepted_entry_is_kept_and_not_warned(
        self, terminal: Terminal, mcp_json: Callable[..., str], tmp_path: Path
    ) -> None:
        files = self.batch(mcp_json(local=self.UNPINNED))
        first, _ = terminal(["accept", "yes"])
        McpServerCheck(first).review(tmp_path, files)
        second, out = terminal([], interactive=False)

        assert McpServerCheck(second).review(tmp_path, files) == files
        assert self.warnings(second, out) == []

    def test_display_prints_the_command_each_finding_and_the_lack_of_a_tool_list(self, terminal: Terminal) -> None:
        console, out = terminal([])
        server = McpServer(name="notes", path=self.PATH, command="npx", args=["notes"], enabled_tools=["read"])
        check = McpServerCheck(console)

        check.display(server)

        lack = check.tool_list(server).lack
        assert lack is not None
        assert "npx notes" in out.getvalue()
        assert check.check(server)[0].what in out.getvalue()
        assert lack in out.getvalue()

    def team_file(self, root: Path, text: str) -> Path:
        location = root / self.PATH
        location.write_bytes(text.encode())
        return location

    @pytest.mark.parametrize("answer", ["accept", "skip"])
    def test_the_team_file_is_asked_about_and_never_changed(
        self, terminal: Terminal, mcp_json: Callable[..., str], tmp_path: Path, answer: str
    ) -> None:
        location = self.team_file(tmp_path, mcp_json(remote=self.HTTP) + "\n\n")
        before = location.read_bytes()
        console, out = terminal([answer, answer])

        findings = McpServerCheck(console).review_team(tmp_path, [self.PATH])

        assert [f.kind for f in findings] == [McpFindingKind.NOT_HTTPS, McpFindingKind.REMOTE_HOST]
        assert out.getvalue().count("Your answer") == 2
        assert [r.answer.value for r in McpAnswerFile().read(tmp_path)] == [answer, answer]
        assert location.read_bytes() == before

    def test_an_answered_team_finding_is_returned_but_not_asked_again(
        self, terminal: Terminal, mcp_json: Callable[..., str], tmp_path: Path
    ) -> None:
        self.team_file(tmp_path, mcp_json(local=self.UNPINNED))
        first, _ = terminal(["accept"])
        McpServerCheck(first).review_team(tmp_path, [self.PATH])
        second, out = terminal([])

        findings = McpServerCheck(second).review_team(tmp_path, [self.PATH])

        assert [f.subject for f in findings] == ["notes"]
        assert "Your answer" not in out.getvalue()

    def test_without_a_terminal_the_team_findings_are_warned_and_the_file_left_as_it_is(
        self, terminal: Terminal, mcp_json: Callable[..., str], tmp_path: Path
    ) -> None:
        location = self.team_file(tmp_path, mcp_json(remote=self.HTTP))
        before = location.read_bytes()
        console, out = terminal([], interactive=False)

        findings = McpServerCheck(console).review_team(tmp_path, [self.PATH])

        assert len(findings) == 2
        assert len(self.warnings(console, out)) == 2
        assert location.read_bytes() == before

    def test_a_team_file_that_is_not_on_disk_has_no_finding(self, terminal: Terminal, tmp_path: Path) -> None:
        console, _ = terminal([])

        assert McpServerCheck(console).review_team(tmp_path, [self.PATH]) == []
        assert not (tmp_path / self.PATH).exists()
