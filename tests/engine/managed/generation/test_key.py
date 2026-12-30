from __future__ import annotations

import json
import tomllib
from pathlib import Path
from typing import Tuple

import pytest

from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.exception import SESettingsFileUnparsable
from hscaffold.engine.managed.file.key.key import KeyManagedFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.entry.entry import ManifestEntry

VERSION = "1.2.3"
CODEX = ".codex/config.toml"
MCP = ".mcp.json"
MANIFEST = ".hscaffold/manifest.json"

CODEX_RENDER = """sandbox_mode = "workspace-write"

[mcp_servers.docs]
command = "npx"
args = ["docs-mcp@1.2.3"]
"""
CODEX_TEAM = """
# Our own server, kept by hand.
[mcp_servers.team]
command = "team-mcp"
"""
CODEX_EXISTING = (
    """# The team's settings.
model = "team-model"  # chosen by us
"""
    + CODEX_TEAM
)

MCP_RENDER = json.dumps({"mcpServers": {"docs": {"command": "npx", "args": ["docs-mcp@1.2.3"]}}}, indent=2) + "\n"
MCP_EXISTING = json.dumps({"teamKey": "team-value", "mcpServers": {"team": {"command": "team-mcp"}}}, indent=2) + "\n"
MCP_BEFORE = (
    json.dumps(
        {
            "mcpServers": {"docs": {"command": "npx", "args": ["docs-mcp@1.2.3"]}, "team": {"command": "team-mcp"}},
            "teamKey": "team-value",
        },
        indent=2,
    )
    + "\n"
)

KEY_MANAGED = [
    pytest.param(CODEX, CODEX_RENDER, CODEX_EXISTING, "sandbox_mode", id="toml"),
    pytest.param(MCP, MCP_RENDER, MCP_EXISTING, "mcpServers.docs.command", id="json"),
]


def a_file(path: str, text: str) -> Tuple[ManagedFile, bytes]:
    managed = ManagedFile(path=path, tool="codex", kind=ManagedFileKind.PERMISSIONS, template=f"permissions/{path}.j2")
    return managed, text.encode("utf-8")


def put(root: Path, path: str, text: str) -> Path:
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(text.encode("utf-8"))
    return target


def parsed(path: str, text: str) -> str:
    data = tomllib.loads(text) if path.endswith(".toml") else json.loads(text)
    return json.dumps(data, sort_keys=True)


def entry_of(root: Path, path: str) -> ManifestEntry:
    manifest = ManifestFile().read(root)
    assert manifest is not None
    entry = manifest.entry(path)
    assert entry is not None
    return entry


class TestGenerationKeyManaged:
    def generation(self, root: Path) -> Generation:
        return Generation(root, AiToolScope.PROJECT, VERSION)

    def test_a_team_table_and_key_of_the_codex_file_are_merged_not_replaced(self, tmp_path: Path) -> None:
        target = put(tmp_path, CODEX, CODEX_EXISTING)
        self.generation(tmp_path).generate([a_file(CODEX, CODEX_RENDER)])
        text = target.read_text(encoding="utf-8")
        data = tomllib.loads(text)
        assert data["model"] == "team-model"
        assert data["mcp_servers"]["team"] == {"command": "team-mcp"}
        assert data["sandbox_mode"] == "workspace-write"
        assert data["mcp_servers"]["docs"] == {"command": "npx", "args": ["docs-mcp@1.2.3"]}
        assert "# The team's settings." in text
        assert "# chosen by us" in text
        assert "# Our own server, kept by hand." in text

    def test_a_team_key_and_server_of_the_mcp_file_are_merged_not_replaced(self, tmp_path: Path) -> None:
        target = put(tmp_path, MCP, MCP_EXISTING)
        self.generation(tmp_path).generate([a_file(MCP, MCP_RENDER)])
        data = json.loads(target.read_text(encoding="utf-8"))
        assert data["teamKey"] == "team-value"
        assert data["mcpServers"]["team"] == {"command": "team-mcp"}
        assert data["mcpServers"]["docs"] == {"command": "npx", "args": ["docs-mcp@1.2.3"]}

    @pytest.mark.parametrize(("path", "render", "existing", "key"), KEY_MANAGED)
    def test_the_entry_of_a_key_managed_file_lists_the_keys_and_digest_of_the_harness_part(
        self, tmp_path: Path, path: str, render: str, existing: str, key: str
    ) -> None:
        target = put(tmp_path, path, existing)
        manifest = self.generation(tmp_path).generate([a_file(path, render)])
        part = KeyManagedFile().part(path, render.encode("utf-8"))
        entry = entry_of(tmp_path, path)
        assert entry == manifest.entry(path)
        assert entry.keys == KeyManagedFile().keys(part)
        assert entry.keys is not None
        assert key in [managed.key for managed in entry.keys]
        assert entry.hash == KeyManagedFile().digest(part)
        assert entry.hash != TextFile().digest(target.read_bytes())

    @pytest.mark.parametrize(("path", "render", "existing", "key"), KEY_MANAGED)
    def test_a_second_run_changes_no_file_and_not_the_manifest(
        self, tmp_path: Path, path: str, render: str, existing: str, key: str
    ) -> None:
        put(tmp_path, path, existing)
        self.generation(tmp_path).generate([a_file(path, render)])
        first = [((tmp_path / name).read_bytes(), (tmp_path / name).stat().st_mtime_ns) for name in (path, MANIFEST)]
        assert key in [managed.key for managed in entry_of(tmp_path, path).keys or []]
        self.generation(tmp_path).generate([a_file(path, render)])
        second = [((tmp_path / name).read_bytes(), (tmp_path / name).stat().st_mtime_ns) for name in (path, MANIFEST)]
        assert second == first

    @pytest.mark.parametrize(
        ("path", "render", "before"),
        [
            pytest.param(CODEX, CODEX_RENDER, CODEX_RENDER + CODEX_TEAM, id="toml"),
            pytest.param(MCP, MCP_RENDER, MCP_BEFORE, id="json"),
        ],
    )
    def test_a_file_managed_whole_before_keeps_every_byte_the_harness_did_not_write(
        self, tmp_path: Path, path: str, render: str, before: str
    ) -> None:
        target = put(tmp_path, path, before)
        entry = {
            "path": path,
            "tool": "codex",
            "kind": "permissions",
            "template": f"permissions/{path}.j2",
            "hash": TextFile().digest(render.encode("utf-8")),
        }
        data = {"manifest-version": 1, "engine-version": "1.0.0", "scope": "project", "root": ".", "files": [entry]}
        put(tmp_path, MANIFEST, json.dumps(data, sort_keys=True, indent=2) + "\n")
        self.generation(tmp_path).generate([a_file(path, render)])
        assert target.read_bytes() == before.encode("utf-8")
        assert entry_of(tmp_path, path).keys

    def test_an_empty_harness_part_gets_an_empty_list_of_keys_and_a_second_run_changes_nothing(
        self, tmp_path: Path
    ) -> None:
        render = '{"mcpServers": {}}\n'
        self.generation(tmp_path).generate([a_file(MCP, render)])
        entry = entry_of(tmp_path, MCP)
        assert entry.keys == []
        assert entry.hash == KeyManagedFile().digest(KeyManagedFile().part(MCP, render.encode("utf-8")))
        first = [((tmp_path / name).read_bytes(), (tmp_path / name).stat().st_mtime_ns) for name in (MCP, MANIFEST)]
        self.generation(tmp_path).generate([a_file(MCP, render)])
        second = [((tmp_path / name).read_bytes(), (tmp_path / name).stat().st_mtime_ns) for name in (MCP, MANIFEST)]
        assert second == first

    def test_a_changed_harness_value_keeps_every_line_of_the_team(self, tmp_path: Path) -> None:
        target = put(tmp_path, CODEX, CODEX_EXISTING)
        self.generation(tmp_path).generate([a_file(CODEX, CODEX_RENDER)])
        changed = CODEX_RENDER.replace("workspace-write", "read-only")
        self.generation(tmp_path).generate([a_file(CODEX, changed)])
        text = target.read_text(encoding="utf-8")
        assert tomllib.loads(text)["sandbox_mode"] == "read-only"
        for line in CODEX_EXISTING.splitlines():
            assert line in text.splitlines()

    @pytest.mark.parametrize(("path", "render"), [(CODEX, CODEX_RENDER), (MCP, MCP_RENDER)])
    def test_an_absent_key_managed_file_is_created_with_the_harness_part(
        self, tmp_path: Path, path: str, render: str
    ) -> None:
        self.generation(tmp_path).generate([a_file(path, render)])
        assert parsed(path, (tmp_path / path).read_text(encoding="utf-8")) == parsed(path, render)
        assert entry_of(tmp_path, path).keys

    def test_a_file_that_is_not_key_managed_is_written_whole_with_no_keys(self, tmp_path: Path) -> None:
        target = put(tmp_path, "rules/net.md", "the team's text\n")
        self.generation(tmp_path).generate([a_file("rules/net.md", "new text\n"), a_file(MCP, MCP_RENDER)])
        assert target.read_bytes() == b"new text\n"
        entry = entry_of(tmp_path, "rules/net.md")
        assert entry.keys is None
        assert entry.hash == TextFile().digest(b"new text\n")
        assert entry_of(tmp_path, MCP).keys

    @pytest.mark.parametrize(("path", "broken"), [(CODEX, "= broken\n"), (MCP, "{not json\n")])
    def test_an_unparsable_key_managed_file_is_refused_before_anything_is_written(
        self, tmp_path: Path, path: str, broken: str
    ) -> None:
        target = put(tmp_path, path, broken)
        render = CODEX_RENDER if path == CODEX else MCP_RENDER
        batch = [a_file("-first.md", "first\n"), a_file(path, render)]
        with pytest.raises(SESettingsFileUnparsable):
            self.generation(tmp_path).generate(batch)
        assert target.read_text(encoding="utf-8") == broken
        assert not (tmp_path / "-first.md").exists()
        assert not (tmp_path / MANIFEST).exists()
