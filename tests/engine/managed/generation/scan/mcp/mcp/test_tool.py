from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.generation.scan.mcp.mcp import McpServerCheck
from hscaffold.model.engine.managed.safety.mcp.server.server import McpServer

WITHOUT_LIST = [
    ".mcp.json",
    ".gemini/settings.json",
    ".agents/mcp_config.json",
    ".cursor/mcp.json",
    ".grok/config.toml",
    "opencode.json",
]


class TestMcpServerCheckToolList:
    def server(self, path: str, tools: List[str]) -> McpServer:
        return McpServer(name="notes", path=path, command="server", enabled_tools=tools)

    def test_codex_has_the_list_written_under_enabled_tools(self) -> None:
        listed = McpServerCheck().tool_list(self.server(".codex/config.toml", ["read", "search"]))

        assert (listed.server, listed.key, listed.tools, listed.lack) == (
            "notes",
            "enabled_tools",
            ["read", "search"],
            None,
        )

    @pytest.mark.parametrize("path", WITHOUT_LIST)
    def test_a_tool_without_a_per_server_list_reports_the_lack(self, path: str) -> None:
        listed = McpServerCheck().tool_list(self.server(path, ["read"]))

        assert listed.key is None
        assert listed.lack is not None
        assert "every tool" in listed.lack

    @pytest.mark.parametrize("path", [".codex/config.toml", ".mcp.json"])
    def test_a_server_without_enabled_tools_has_neither_a_list_nor_a_lack(self, path: str) -> None:
        listed = McpServerCheck().tool_list(self.server(path, []))

        assert listed.tools == []
        assert listed.lack is None
