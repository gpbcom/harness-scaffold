from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Callable, Dict, List, Tuple

import pytest
from pydantic import JsonValue

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.engine.managed.generation.scan.mcp.exception import SEMcpServerCredentialRefused
from hscaffold.engine.managed.generation.scan.mcp.mcp import McpServerCheck
from hscaffold.engine.managed.generation.scan.scan import SafetyScan
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile

CODEX = ".codex/config.toml"
MCP = ".mcp.json"
RULE = "rules/net.md"
MANIFEST = ".hscaffold/manifest.json"
TOKEN = "ghp_" + "a" * 36

Terminal = Callable[..., Tuple[TerminalConsole, io.StringIO]]


def a_file(path: str, text: str) -> Tuple[ManagedFile, bytes]:
    managed = ManagedFile(path=path, tool="codex", kind=ManagedFileKind.PERMISSIONS, template=f"permissions/{path}.j2")
    return managed, text.encode("utf-8")


def a_server_file(path: str, server: Dict[str, JsonValue]) -> Tuple[ManagedFile, bytes]:
    if path == MCP:
        return a_file(path, json.dumps({"mcpServers": {"docs": server}}, indent=2) + "\n")
    lines = ["[mcp_servers.docs]"]
    tables: List[str] = []
    for key, value in server.items():
        if isinstance(value, dict):
            tables.append(f"[mcp_servers.docs.{key}]")
            tables.extend(f"{name} = {json.dumps(item)}" for name, item in value.items())
        else:
            lines.append(f"{key} = {json.dumps(value)}")
    return a_file(path, "\n".join(lines + tables) + "\n")


def manifest_paths(root: Path) -> List[str]:
    data = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    return [entry["path"] for entry in data["files"]]


UNPINNED: Dict[str, JsonValue] = {"command": "npx", "args": ["docs-mcp"]}
PINNED: Dict[str, JsonValue] = {"command": "npx", "args": ["docs-mcp@1.2.3"]}


class TestGenerationMcpReview:
    @pytest.fixture
    def terminal(self, monkeypatch: pytest.MonkeyPatch) -> Terminal:
        def build(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO]:
            out = io.StringIO()
            keys = io.StringIO("".join(line + "\n" for line in lines))
            monkeypatch.setattr(out, "isatty", lambda: True)
            monkeypatch.setattr(keys, "isatty", lambda: True)
            environment = {"TERM": "xterm-256color", "COLUMNS": "200", "NO_COLOR": "1"}
            probe = ModeProbe(environment=environment, stdout=out, stdin=keys, non_interactive=not interactive)
            return TerminalConsole(probe), out

        return build

    def generation(self, root: Path, console: TerminalConsole) -> Generation:
        check = McpServerCheck(console=console, scan=SafetyScan(console))
        return Generation(root, AiToolScope.PROJECT, "1.0.0", scan=SafetyScan(console), mcp_check=check)

    @pytest.mark.parametrize("path", [MCP, CODEX])
    @pytest.mark.parametrize(
        "server",
        [
            pytest.param({**PINNED, "env": {"GITHUB_TOKEN": TOKEN}}, id="env"),
            pytest.param({**PINNED, "args": ["docs-mcp@1.2.3", "--token", TOKEN]}, id="args"),
            pytest.param({"url": "https://example.test/mcp", "headers": {"Authorization": TOKEN}}, id="headers"),
        ],
    )
    def test_a_credential_is_refused_with_nothing_written_and_no_manifest(
        self, tmp_path: Path, terminal: Terminal, path: str, server: Dict[str, JsonValue]
    ) -> None:
        console, _ = terminal([], interactive=False)
        batch = [a_file(RULE, "A rule.\n"), a_server_file(path, server)]
        with pytest.raises(SEMcpServerCredentialRefused):
            self.generation(tmp_path, console).generate(batch)
        assert not (tmp_path / path).exists()
        assert not (tmp_path / RULE).exists()
        assert not (tmp_path / MANIFEST).exists()

    @pytest.mark.parametrize("path", [MCP, CODEX])
    def test_an_environment_reference_passes(self, tmp_path: Path, terminal: Terminal, path: str) -> None:
        console, _ = terminal([], interactive=False)
        server: Dict[str, JsonValue] = {**PINNED, "env": {"GITHUB_TOKEN": "${GITHUB_TOKEN}"}}
        self.generation(tmp_path, console).generate([a_server_file(path, server)])
        assert (tmp_path / path).is_file()
        assert manifest_paths(tmp_path) == [path]

    @pytest.mark.parametrize("path", [MCP, CODEX])
    @pytest.mark.parametrize(
        ("server", "shown"),
        [
            pytest.param(UNPINNED, "npx docs-mcp", id="unpinned"),
            pytest.param({"url": "http://example.test/mcp"}, "http://example.test/mcp", id="http"),
        ],
    )
    def test_an_unanswered_finding_without_a_terminal_leaves_the_file_out(
        self, tmp_path: Path, terminal: Terminal, path: str, server: Dict[str, JsonValue], shown: str
    ) -> None:
        console, out = terminal([], interactive=False)
        batch = [a_file(RULE, "A rule.\n"), a_server_file(path, server)]
        manifest = self.generation(tmp_path, console).generate(batch)
        assert not (tmp_path / path).exists()
        assert [entry.path for entry in manifest.files] == [RULE]
        assert manifest_paths(tmp_path) == [RULE]
        assert (tmp_path / RULE).is_file()
        assert shown in out.getvalue()

    def test_a_left_out_file_already_on_disk_keeps_its_bytes(self, tmp_path: Path, terminal: Terminal) -> None:
        console, _ = terminal([], interactive=False)
        target = tmp_path / MCP
        target.write_bytes(b'{"teamKey": "team-value"}\n')
        self.generation(tmp_path, console).generate([a_server_file(MCP, UNPINNED)])
        assert target.read_bytes() == b'{"teamKey": "team-value"}\n'
        assert manifest_paths(tmp_path) == []

    def test_the_exact_command_of_a_server_is_shown_before_it_is_written(
        self, tmp_path: Path, terminal: Terminal
    ) -> None:
        console, out = terminal([], interactive=False)
        self.generation(tmp_path, console).generate([a_server_file(MCP, PINNED)])
        assert "npx docs-mcp@1.2.3" in out.getvalue()
        assert (tmp_path / MCP).is_file()

    def test_a_server_answered_skip_leaves_its_file_out(self, tmp_path: Path, terminal: Terminal) -> None:
        console, _ = terminal(["skip", "yes"])
        batch = [a_file(RULE, "A rule.\n"), a_server_file(MCP, UNPINNED)]
        self.generation(tmp_path, console).generate(batch)
        assert not (tmp_path / MCP).exists()
        assert manifest_paths(tmp_path) == [RULE]

    def test_an_accepted_finding_is_not_asked_again_for_an_unchanged_entry(
        self, tmp_path: Path, terminal: Terminal
    ) -> None:
        console, _ = terminal(["accept", "yes"])
        self.generation(tmp_path, console).generate([a_server_file(MCP, UNPINNED)])
        assert (tmp_path / MCP).is_file()
        written = (tmp_path / MCP).read_bytes()
        later, _ = terminal([], interactive=False)
        manifest = self.generation(tmp_path, later).generate([a_server_file(MCP, UNPINNED)])
        assert [entry.path for entry in manifest.files] == [MCP]
        assert (tmp_path / MCP).read_bytes() == written

    def test_a_changed_entry_is_checked_anew(self, tmp_path: Path, terminal: Terminal) -> None:
        console, _ = terminal(["accept", "yes"])
        self.generation(tmp_path, console).generate([a_server_file(MCP, UNPINNED)])
        written = (tmp_path / MCP).read_bytes()
        later, out = terminal([], interactive=False)
        changed: Dict[str, JsonValue] = {"command": "npx", "args": ["other-mcp"]}
        self.generation(tmp_path, later).generate([a_server_file(MCP, changed)])
        assert (tmp_path / MCP).read_bytes() == written
        assert "npx other-mcp" in out.getvalue()

    def test_without_a_check_the_generation_builds_its_own(self, tmp_path: Path) -> None:
        assert isinstance(Generation(tmp_path, AiToolScope.PROJECT, "1.0.0").mcp_check, McpServerCheck)
