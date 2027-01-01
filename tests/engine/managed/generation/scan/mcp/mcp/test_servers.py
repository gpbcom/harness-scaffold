from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.generation.scan.mcp.exception import SEMcpServerFileUnparsable
from hscaffold.engine.managed.generation.scan.mcp.mcp import McpServerCheck
from hscaffold.model.engine.managed.safety.mcp.enums import McpServerOwner

FILES = [
    ".mcp.json",
    ".codex/config.toml",
    ".gemini/settings.json",
    ".agents/mcp_config.json",
    ".cursor/mcp.json",
    ".grok/config.toml",
    "opencode.json",
]


class TestMcpServerCheckServers:
    @pytest.mark.parametrize("path", FILES)
    def test_the_entries_of_each_key_managed_file_are_read_sorted_by_name(
        self, server_files: Dict[str, str], path: str
    ) -> None:
        servers = McpServerCheck().servers(path, server_files[path], McpServerOwner.PACK)

        assert [server.name for server in servers] == ["alpha", "zulu"]
        assert [server.path for server in servers] == [path, path]
        assert [server.owner for server in servers] == [McpServerOwner.PACK, McpServerOwner.PACK]

    @pytest.mark.parametrize("path", FILES)
    def test_a_command_entry_holds_its_command_arguments_and_environment(
        self, server_files: Dict[str, str], path: str
    ) -> None:
        alpha = McpServerCheck().servers(path, server_files[path], McpServerOwner.HARNESS)[0]

        assert alpha.command == "npx"
        assert alpha.args == ["-y", "notes@1.2.3"]
        assert alpha.model_dump()["env"] == {"NOTES_HOME": "${NOTES_HOME}"}
        assert alpha.url is None
        assert alpha.shown == "npx -y notes@1.2.3"

    @pytest.mark.parametrize("path", FILES)
    def test_a_remote_entry_holds_its_address_and_headers(self, server_files: Dict[str, str], path: str) -> None:
        zulu = McpServerCheck().servers(path, server_files[path], McpServerOwner.HARNESS)[1]

        assert zulu.url == "https://mcp.example.com/mcp"
        assert zulu.model_dump()["headers"] == {"Authorization": "${TOKEN}"}
        assert zulu.command is None

    def test_the_enabled_tools_of_an_entry_are_read(self, server_files: Dict[str, str]) -> None:
        path = ".codex/config.toml"

        alpha = McpServerCheck().servers(path, server_files[path], McpServerOwner.HARNESS)[0]

        assert alpha.enabled_tools == ["read", "search"]

    @pytest.mark.parametrize(
        ("path", "text"),
        [
            ("CLAUDE.md", "# Instructions\n"),
            (".claude/settings.json", '{"mcpServers": {"a": {"command": "npx"}}}'),
            (".mcp.json", '{"other": {}}'),
        ],
    )
    def test_a_file_without_a_servers_key_gives_no_server(self, path: str, text: str) -> None:
        assert McpServerCheck().servers(path, text, McpServerOwner.HARNESS) == []

    @pytest.mark.parametrize(
        ("path", "text"),
        [
            (".mcp.json", "{not json"),
            (".codex/config.toml", "[mcp_servers.a\n"),
            (".mcp.json", '{"mcpServers": {"a": "npx"}}'),
            (".mcp.json", '{"mcpServers": {"a": {"args": ["x"]}}}'),
        ],
    )
    def test_an_unparsable_file_or_entry_is_refused(self, path: str, text: str) -> None:
        with pytest.raises(SEMcpServerFileUnparsable):
            McpServerCheck().servers(path, text, McpServerOwner.HARNESS)
