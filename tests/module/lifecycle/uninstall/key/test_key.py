from __future__ import annotations

import asyncio
import json
import tomllib
from pathlib import Path
from typing import Callable, Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.file.key.key import KeyManagedFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.manifest.entry.entry import ManifestEntry
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.uninstall.uninstall import Uninstall
from tests.module.lifecycle.uninstall.helpers import MANAGED_PATHS, install, output_of, snapshot

CODEX = ".codex/config.toml"
MCP = ".mcp.json"
PATHS = [CODEX, MCP]
TOOLS = {CODEX: "codex", MCP: "claude-code"}
HARNESS = {
    CODEX: 'approval_policy = "on-request"\n\n[mcp_servers.harness]\ncommand = "harness-server"\n',
    MCP: '{"mcpServers": {"harness": {"command": "harness-server"}}, "harnessFlag": "on-request"}\n',
}
TEAM = {
    CODEX: 'model = "team-model"\n\n[mcp_servers.team]\ncommand = "team-server"\n',
    MCP: '{"teamKey": "team-model", "mcpServers": {"team": {"command": "team-server"}}}\n',
}


def data_of(path: str, text: str) -> Dict[str, JsonValue]:
    return tomllib.loads(text) if path.endswith(".toml") else json.loads(text)


def add_entry(root: Path, entry: ManifestEntry) -> None:
    manifest = ManifestFile().read(root)
    assert manifest is not None
    updated = manifest.model_copy(update={"files": [*manifest.files, entry]})
    ManifestFile().save(updated, ManifestFile().location(root))


def entry_of(path: str, digest: str, keys: Optional[List[Dict[str, str]]] = None) -> ManifestEntry:
    data: Dict[str, JsonValue] = {
        "path": path,
        "tool": TOOLS[path],
        "kind": ManagedFileKind.PERMISSIONS.value,
        "template": f"settings/{path}.j2",
        "hash": digest,
    }
    if keys is not None:
        data["keys"] = [dict(key) for key in keys]
    return ManifestEntry.model_validate(data)


def install_keyed(root: Path, path: str, team: Optional[str] = None) -> None:
    """Merge the harness's part of one file into the team's, and list it in the manifest with its keys."""
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    if team is not None:
        target.write_text(team, encoding="utf-8")
    key_files = KeyManagedFile()
    part = key_files.part(path, HARNESS[path].encode("utf-8"))
    key_files.write(root, part)
    keys = [key.model_dump(mode="json") for key in key_files.keys(part)]
    add_entry(root, entry_of(path, key_files.digest(part), keys))


def change_harness_key(root: Path, path: str) -> bytes:
    target = root / path
    text = target.read_text(encoding="utf-8")
    assert "harness-server" in text
    target.write_text(text.replace("harness-server", "team-changed"), encoding="utf-8")
    return target.read_bytes()


def manifest_paths(root: Path) -> List[str]:
    manifest = ManifestFile().read(root)
    return [entry.path for entry in manifest.files] if manifest else []


class TestUninstallKeyManaged:
    @pytest.mark.parametrize("path", PATHS)
    def test_a_file_with_team_keys_is_kept_with_only_the_team_keys(
        self, roots: ScopeRoots, console_for: Callable[..., TerminalConsole], path: str
    ) -> None:
        install(roots.project, AiToolScope.PROJECT)
        install_keyed(roots.project, path, TEAM[path])
        console = console_for("y\n")
        code = asyncio.run(Uninstall(roots, AiToolScope.PROJECT, console=console).uninstall())
        assert code == ExitCode.SUCCESS
        assert "edited by hand" not in output_of(console)
        assert data_of(path, (roots.project / path).read_text(encoding="utf-8")) == data_of(path, TEAM[path])
        for managed in MANAGED_PATHS:
            assert not (roots.project / managed).exists()
        assert not ManifestFile().location(roots.project).exists()

    @pytest.mark.parametrize("path", PATHS)
    def test_a_file_holding_only_harness_keys_is_removed(
        self, roots: ScopeRoots, console_for: Callable[..., TerminalConsole], path: str
    ) -> None:
        install(roots.project, AiToolScope.PROJECT, [])
        install_keyed(roots.project, path)
        code = asyncio.run(Uninstall(roots, AiToolScope.PROJECT, console=console_for("y\n")).uninstall())
        assert code == ExitCode.SUCCESS
        assert not (roots.project / path).exists()
        assert not ManifestFile().location(roots.project).exists()

    @pytest.mark.parametrize("path", PATHS)
    def test_a_dry_run_leaves_a_key_managed_file_and_the_manifest_as_they_are(
        self, roots: ScopeRoots, console_for: Callable[..., TerminalConsole], path: str
    ) -> None:
        install(roots.project, AiToolScope.PROJECT, [])
        install_keyed(roots.project, path, TEAM[path])
        before = snapshot(roots.project)
        console = console_for("")
        code = asyncio.run(Uninstall(roots, AiToolScope.PROJECT, dry_run=True, console=console).uninstall())
        assert code == ExitCode.SUCCESS
        assert path in output_of(console)
        assert "edited by hand" not in output_of(console)
        assert snapshot(roots.project) == before

    @pytest.mark.parametrize("path", PATHS)
    @pytest.mark.parametrize(("answers", "assume_yes"), [("n\n", False), ("", True)])
    def test_a_changed_harness_key_is_shown_as_drifted_and_the_file_is_kept(
        self,
        roots: ScopeRoots,
        console_for: Callable[..., TerminalConsole],
        path: str,
        answers: str,
        assume_yes: bool,
    ) -> None:
        install(roots.project, AiToolScope.PROJECT, [])
        install_keyed(roots.project, path, TEAM[path])
        changed = change_harness_key(roots.project, path)
        console = console_for(answers, interactive=not assume_yes)
        code = asyncio.run(Uninstall(roots, AiToolScope.PROJECT, assume_yes=assume_yes, console=console).uninstall())
        assert code == ExitCode.FAILURE
        assert path in output_of(console)
        assert "edited by hand" in output_of(console)
        assert (roots.project / path).read_bytes() == changed
        assert manifest_paths(roots.project) == [path]

    @pytest.mark.parametrize("path", PATHS)
    def test_a_confirmed_drifted_file_is_backed_up_and_loses_its_untouched_harness_keys(
        self, roots: ScopeRoots, console_for: Callable[..., TerminalConsole], path: str
    ) -> None:
        install(roots.project, AiToolScope.PROJECT, [])
        install_keyed(roots.project, path, TEAM[path])
        changed = change_harness_key(roots.project, path)
        code = asyncio.run(Uninstall(roots, AiToolScope.PROJECT, console=console_for("y\ny\n")).uninstall())
        assert code == ExitCode.SUCCESS
        backups = [item for item in (roots.project / ".hscaffold" / "backups").rglob("*") if item.is_file()]
        assert [item.read_bytes() for item in backups] == [changed]
        text = (roots.project / path).read_text(encoding="utf-8")
        assert "on-request" not in text
        assert "team-model" in text
        assert "team-server" in text
        assert manifest_paths(roots.project) == []

    @pytest.mark.parametrize(
        ("content", "kept"),
        [
            pytest.param('{"mcpServers": {}}\n', False, id="harness-part-only"),
            pytest.param('{"mcpServers": {"team": {"command": "team-server"}}}\n', True, id="team-server"),
        ],
    )
    def test_a_file_whose_harness_part_has_no_key_is_removed_only_without_team_content(
        self, roots: ScopeRoots, console_for: Callable[..., TerminalConsole], content: str, kept: bool
    ) -> None:
        install(roots.project, AiToolScope.PROJECT, [])
        key_files = KeyManagedFile()
        digest = key_files.digest(key_files.part(MCP, b'{"mcpServers": {}}\n'))
        (roots.project / MCP).write_bytes(content.encode("utf-8"))
        add_entry(roots.project, entry_of(MCP, digest, []))
        code = asyncio.run(Uninstall(roots, AiToolScope.PROJECT, console=console_for("y\n")).uninstall())
        assert code == ExitCode.SUCCESS
        assert (roots.project / MCP).exists() is kept
        if kept:
            assert (roots.project / MCP).read_bytes() == content.encode("utf-8")
        assert not ManifestFile().location(roots.project).exists()

    def test_a_file_whose_entry_has_no_keys_is_removed_whole(
        self, roots: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        install(roots.project, AiToolScope.PROJECT, [])
        content = TEAM[MCP].encode("utf-8")
        (roots.project / MCP).write_bytes(content)
        add_entry(roots.project, entry_of(MCP, TextFile().digest(content)))
        code = asyncio.run(Uninstall(roots, AiToolScope.PROJECT, console=console_for("y\n")).uninstall())
        assert code == ExitCode.SUCCESS
        assert not (roots.project / MCP).exists()
        assert not ManifestFile().location(roots.project).exists()
