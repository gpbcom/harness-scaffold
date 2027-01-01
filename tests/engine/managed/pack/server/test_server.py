from __future__ import annotations

# Standard library imports
import json
import tomllib
from pathlib import Path
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.pack.pack import PinnedPacks
from hscaffold.engine.managed.pack.server.server import PackServerRender
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.opencode.opencode import OpenCodeAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.registry.source.server.enums import PackServerShape

SECRET = "value-that-must-never-be-written"


class TestPackServerRender:
    def _render(self, project: Path) -> PackServerRender:
        return PackServerRender(PinnedPacks(project))

    def _reference(self, path: str, name: str) -> str:
        _, prefix, suffix = PackServerRender.SURFACES[path]
        return f"{prefix}{name}{suffix}"

    def test_the_template_prefix_is_pinned(self) -> None:
        assert PackServerRender.TEMPLATE_PREFIX == "pack-server"

    @pytest.mark.parametrize(
        ("adapter_class", "paths"),
        [
            (ClaudeCodeAdapter, [".mcp.json"]),
            (CodexAdapter, [".codex/config.toml"]),
            (GeminiAdapter, [".gemini/settings.json"]),
            (CursorAdapter, [".cursor/mcp.json", ".grok/config.toml"]),
            (AntigravityAdapter, [".agents/mcp_config.json"]),
            (OpenCodeAdapter, ["opencode.json"]),
        ],
    )
    def test_the_paths_are_the_mcp_files_of_the_tool(
        self, project: Path, adapter_class: Type[AiToolAdapter], paths: List[str]
    ) -> None:
        assert self._render(project).paths(adapter_class(), AiToolScope.PROJECT) == paths

    @pytest.mark.parametrize(
        ("adapter_class", "path"),
        [
            (ClaudeCodeAdapter, ".mcp.json"),
            (GeminiAdapter, ".gemini/settings.json"),
            (CursorAdapter, ".cursor/mcp.json"),
            (AntigravityAdapter, ".agents/mcp_config.json"),
        ],
    )
    def test_a_json_file_gets_each_server_beside_the_harness_entries(
        self, project: Path, monkeypatch: pytest.MonkeyPatch, adapter_class: Type[AiToolAdapter], path: str
    ) -> None:
        monkeypatch.setenv("DOCS_TOKEN", SECRET)
        text = json.dumps({"mcpServers": {"kept": {"command": "kept-server"}}})

        result = self._render(project).apply(adapter_class(), path, text)

        servers = json.loads(result)["mcpServers"]
        assert servers["kept"] == {"command": "kept-server"}
        assert servers["docs-search"]["command"] == "npx"
        assert servers["docs-search"]["args"] == ["-y", "docs-search@1.2.0"]
        assert servers["docs-search"]["env"] == {"DOCS_TOKEN": self._reference(path, "DOCS_TOKEN")}
        assert servers["web-index"]["url"] == "https://mcp.example.invalid/mcp"
        assert "command" not in servers["web-index"]
        assert "enabled_tools" not in servers["docs-search"]
        assert SECRET not in result

    def test_a_file_with_a_tool_list_gets_the_tools_of_the_server(
        self, project: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("DOCS_TOKEN", SECRET)
        path = ".codex/config.toml"
        text = 'sandbox_mode = "workspace-write"\n\n[mcp_servers.kept]\ncommand = "kept-server"\n'

        result = self._render(project).apply(CodexAdapter(), path, text)

        data = tomllib.loads(result)
        assert data["sandbox_mode"] == "workspace-write"
        assert data["mcp_servers"]["kept"] == {"command": "kept-server"}
        entry = data["mcp_servers"]["docs-search"]
        assert entry["command"] == "npx"
        assert entry["args"] == ["-y", "docs-search@1.2.0"]
        assert entry["env"] == {"DOCS_TOKEN": self._reference(path, "DOCS_TOKEN")}
        assert entry["enabled_tools"] == ["search", "fetch"]
        assert "enabled_tools" not in data["mcp_servers"]["web-index"]
        assert SECRET not in result

    def test_a_combined_entry_holds_the_command_and_arguments_in_one_list(
        self, project: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("DOCS_TOKEN", SECRET)
        path = "opencode.json"
        text = json.dumps({"permission": {}, "mcp": {"kept": {"type": "local", "command": ["kept-server"]}}})

        result = self._render(project).apply(OpenCodeAdapter(), path, text)

        data = json.loads(result)
        assert PackServerRender.SURFACES[path][0] == PackServerShape.COMBINED
        assert data["permission"] == {}
        assert data["mcp"]["kept"] == {"type": "local", "command": ["kept-server"]}
        entry = data["mcp"]["docs-search"]
        assert entry["command"] == ["npx", "-y", "docs-search@1.2.0"]
        assert entry["environment"] == {"DOCS_TOKEN": self._reference(path, "DOCS_TOKEN")}
        assert entry["type"]
        assert data["mcp"]["web-index"]["url"] == "https://mcp.example.invalid/mcp"
        assert data["mcp"]["web-index"]["type"]
        assert SECRET not in result

    def test_another_path_is_returned_unchanged(self, project: Path) -> None:
        text = '{"hooks":{}}'

        assert self._render(project).apply(ClaudeCodeAdapter(), ".claude/settings.json", text) == text
