from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.file.key.key import KeyManagedFile
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from tests.contract.ai.content.helpers import (
    ADAPTERS,
    SERVER_URL,
    TOKEN_NAME,
    at,
    rendered_files,
    server_files,
    table,
)

MCP_FILES = [
    ("claude", ".mcp.json", "mcpServers"),
    ("codex", ".codex/config.toml", "mcp_servers"),
    ("gemini", ".gemini/settings.json", "mcpServers"),
    ("cursor", ".cursor/mcp.json", "mcpServers"),
    ("cursor", ".grok/config.toml", "mcp_servers"),
    ("antigravity", ".agents/mcp_config.json", "mcpServers"),
    ("opencode", "opencode.json", "mcp"),
]
TEAM_FILES = {
    ".json": '{{"{key}": {{"team-server": {{"command": "team-tool"}}}}}}\n',
    ".toml": '[{key}.team-server]\ncommand = "team-tool"\n',
}


class TestPackServerContract:
    def _data(self, path: str, text: str) -> Dict[str, JsonValue]:
        return table(KeyManagedFile().part(path, text.encode("utf-8")).model_dump()["data"])

    @pytest.mark.parametrize(("adapter_name", "path", "key"), MCP_FILES)
    def test_the_servers_are_merged_into_the_mcp_file_and_the_harness_keys_are_kept(
        self,
        adapter_name: str,
        path: str,
        key: str,
        installed_root: Callable[[str, Dict[str, str]], Path],
        bare_root: Path,
        harness_config: HarnessConfig,
    ) -> None:
        root = installed_root("mcp-server", server_files())
        adapter = ADAPTERS[adapter_name]()
        data = self._data(path, rendered_files(root, adapter, harness_config)[path])
        bare = self._data(path, rendered_files(bare_root, adapter, harness_config)[path])
        assert set(table(data[key])) == set(table(bare.get(key, {}))) | {"docs", "tracker"}
        assert {name: value for name, value in data.items() if name != key} == {
            name: value for name, value in bare.items() if name != key
        }
        assert at(data, key, "tracker", "url") == SERVER_URL

    @pytest.mark.parametrize(("adapter_name", "path", "key"), MCP_FILES[:-1])
    def test_a_server_is_written_with_its_command_and_an_environment_reference(
        self,
        adapter_name: str,
        path: str,
        key: str,
        installed_root: Callable[[str, Dict[str, str]], Path],
        harness_config: HarnessConfig,
    ) -> None:
        root = installed_root("mcp-server", server_files())
        data = self._data(path, rendered_files(root, ADAPTERS[adapter_name](), harness_config)[path])
        entry = table(at(data, key, "docs"))
        assert entry["command"] == "docs-server"
        assert entry["args"] == ["--stdio"]
        assert entry["env"] == {TOKEN_NAME: f"${{{TOKEN_NAME}}}"}

    def test_opencode_is_given_the_command_and_its_arguments_as_one_list(
        self, installed_root: Callable[[str, Dict[str, str]], Path], harness_config: HarnessConfig
    ) -> None:
        root = installed_root("mcp-server", server_files())
        text = rendered_files(root, ADAPTERS["opencode"](), harness_config)["opencode.json"]
        entry = table(at(self._data("opencode.json", text), "mcp", "docs"))
        assert entry["command"] == ["docs-server", "--stdio"]
        assert entry["environment"] == {TOKEN_NAME: f"{{env:{TOKEN_NAME}}}"}
        assert entry["type"]

    @pytest.mark.parametrize(("adapter_name", "path", "key"), MCP_FILES)
    def test_the_tool_list_is_written_only_where_the_file_has_one(
        self,
        adapter_name: str,
        path: str,
        key: str,
        installed_root: Callable[[str, Dict[str, str]], Path],
        harness_config: HarnessConfig,
    ) -> None:
        root = installed_root("mcp-server", server_files())
        data = self._data(path, rendered_files(root, ADAPTERS[adapter_name](), harness_config)[path])
        entry = table(at(data, key, "docs"))
        assert entry.get("enabled_tools") == (["search"] if path == ".codex/config.toml" else None)

    @pytest.mark.parametrize(("adapter_name", "path", "key"), MCP_FILES)
    def test_writing_the_file_keeps_the_server_of_the_team(
        self,
        adapter_name: str,
        path: str,
        key: str,
        installed_root: Callable[[str, Dict[str, str]], Path],
        harness_config: HarnessConfig,
        project_folder: Path,
    ) -> None:
        root = installed_root("mcp-server", server_files())
        rendered = rendered_files(root, ADAPTERS[adapter_name](), harness_config)[path]
        target = project_folder / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(TEAM_FILES[target.suffix].format(key=key), encoding="utf-8")
        key_files = KeyManagedFile()
        key_files.write(project_folder, key_files.part(path, rendered.encode("utf-8")))
        merged = table(self._data(path, target.read_text(encoding="utf-8"))[key])
        assert {"team-server", "docs", "tracker"} <= set(merged)
        assert merged["team-server"] == {"command": "team-tool"}
