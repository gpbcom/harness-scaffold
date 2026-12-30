from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Optional, Set

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.managed.exception import SESettingsSpecUnreadable
from hscaffold.engine.managed.file.key.key import KeyManagedFile
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.opencode.opencode import OpenCodeAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.engine.managed.settings.enums import SettingsFormat


class TestKeyManagedCatalog:
    FILES = [
        (".mcp.json", SettingsFormat.JSON, "mcpServers", None),
        (".claude/settings.json", SettingsFormat.JSON, None, None),
        (".codex/config.toml", SettingsFormat.TOML, "mcp_servers", "enabled_tools"),
        (".gemini/settings.json", SettingsFormat.JSON, "mcpServers", None),
        (".agents/mcp_config.json", SettingsFormat.JSON, "mcpServers", None),
        (".cursor/mcp.json", SettingsFormat.JSON, "mcpServers", None),
        (".grok/config.toml", SettingsFormat.TOML, "mcp_servers", None),
        ("opencode.json", SettingsFormat.JSON, "mcp", None),
    ]

    def test_the_catalogue_lists_exactly_the_eight_key_managed_files(self) -> None:
        specs = KeyManagedFile().specs()

        assert [(spec.path, spec.format, spec.servers, spec.tool_list) for spec in specs] == self.FILES

    def test_the_catalogue_holds_exactly_the_key_managed_paths_of_the_adapters(self) -> None:
        declared: Set[str] = set().union(
            ClaudeCodeAdapter().key_managed_paths(AiToolScope.PROJECT),
            CodexAdapter().key_managed_paths(AiToolScope.PROJECT),
            GeminiAdapter().key_managed_paths(AiToolScope.PROJECT),
            AntigravityAdapter().key_managed_paths(AiToolScope.PROJECT),
            CursorAdapter().key_managed_paths(AiToolScope.PROJECT),
            OpenCodeAdapter().key_managed_paths(AiToolScope.PROJECT),
        )

        assert declared == {spec.path for spec in KeyManagedFile().specs()}

    @pytest.mark.parametrize(("path", "servers"), [(path, servers) for path, _, servers, _ in FILES])
    def test_a_listed_path_has_its_spec(self, path: str, servers: Optional[str]) -> None:
        spec = KeyManagedFile().spec(path)

        assert spec is not None
        assert (spec.path, spec.servers) == (path, servers)

    def test_a_backslash_in_a_path_is_read_as_a_slash(self) -> None:
        spec = KeyManagedFile().spec(".codex\\config.toml")

        assert spec is not None
        assert spec.path == ".codex/config.toml"

    @pytest.mark.parametrize("path", ["README.md", "CLAUDE.md", ".claude/settings.local.json", "mcp.json"])
    def test_a_file_managed_whole_has_no_spec(self, path: str) -> None:
        assert KeyManagedFile().spec(path) is None

    def test_the_catalogue_is_read_from_the_section_in_its_order_and_only_once(self, tmp_path: Path) -> None:
        config = tmp_path / "app.yaml"
        config.write_text(
            "key-managed-files:\n  - {path: b.toml, format: toml}\n  - {path: a.json, format: json}\n",
            encoding="utf-8",
        )
        managed = KeyManagedFile(app_config=AppConfigFile(config))

        first = [spec.path for spec in managed.specs()]
        config.write_text("key-managed-files: []\n", encoding="utf-8")

        assert first == ["b.toml", "a.json"]
        assert [spec.path for spec in managed.specs()] == first

    @pytest.mark.parametrize(
        "content",
        [
            None,
            "other: []\n",
            "key-managed-files: [\n",
            "key-managed-files: nothing\n",
            "key-managed-files:\n  - nothing\n",
            "key-managed-files:\n  - {path: a.yaml, format: yaml}\n",
            "key-managed-files:\n  - {format: json}\n",
        ],
        ids=["no-file", "no-section", "not-yaml", "not-a-list", "not-a-mapping", "bad-format", "no-path"],
    )
    def test_a_section_that_cannot_be_read_is_refused(self, tmp_path: Path, content: Optional[str]) -> None:
        config = tmp_path / "app.yaml"
        if content is not None:
            config.write_text(content, encoding="utf-8")

        with pytest.raises(SESettingsSpecUnreadable):
            KeyManagedFile(app_config=AppConfigFile(config)).specs()
