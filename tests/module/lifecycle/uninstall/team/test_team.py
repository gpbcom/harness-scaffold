from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Callable, Dict, List

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.uninstall.uninstall import Uninstall
from tests.module.lifecycle.uninstall.helpers import MANAGED_PATHS, UNMANAGED_PATH, output_of, snapshot


class TestUninstallTeamOwned:
    TEAM: Dict[str, bytes] = {UNMANAGED_PATH: b"my own notes\n", ".claude/agents/team.md": b"# Team agent\n"}
    REASON = "team-owned, left in place"

    def _mark_team_owned(self, root: Path) -> None:
        """Write the team's files and list them as team-owned in the manifest of the scope."""
        location = ManifestFile().location(root)
        data = json.loads(location.read_text(encoding="utf-8"))
        for path, content in self.TEAM.items():
            file = root / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(content)
            data["files"].append(
                {
                    "path": path,
                    "tool": "team",
                    "kind": "agent" if "/agents/" in path else "rule",
                    "template": "none",
                    "hash": TextFile().digest_of(file),
                    "owner": "team",
                }
            )
        location.write_text(json.dumps(data), encoding="utf-8")

    def _listed(self, root: Path) -> List[str]:
        data = json.loads(ManifestFile().location(root).read_text(encoding="utf-8"))
        return sorted(entry["path"] for entry in data["files"])

    def test_the_bytes_of_team_owned_files_stay_after_an_uninstall(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        self._mark_team_owned(installed.project)
        asyncio.run(Uninstall(installed, AiToolScope.PROJECT, console=console_for("y\n")).uninstall())
        for path, content in self.TEAM.items():
            assert (installed.project / path).read_bytes() == content
        for path in MANAGED_PATHS:
            assert not (installed.project / path).exists()

    @pytest.mark.parametrize("dry_run", [True, False])
    def test_the_preview_shows_each_team_owned_file_as_kept(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole], dry_run: bool
    ) -> None:
        self._mark_team_owned(installed.project)
        console = console_for("y\n")
        asyncio.run(Uninstall(installed, AiToolScope.PROJECT, dry_run=dry_run, console=console).uninstall())
        lines = output_of(console).splitlines()
        for path in self.TEAM:
            assert any("kept" in line and path in line and self.REASON in line for line in lines)

    def test_a_changed_team_owned_file_is_never_asked_about_nor_backed_up(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        self._mark_team_owned(installed.project)
        (installed.project / UNMANAGED_PATH).write_bytes(b"changed by the team\n")
        console = console_for("y\n")
        asyncio.run(Uninstall(installed, AiToolScope.PROJECT, console=console).uninstall())
        output = output_of(console)
        assert f"Remove {UNMANAGED_PATH}" not in output
        assert "edited by hand" not in output
        assert (installed.project / UNMANAGED_PATH).read_bytes() == b"changed by the team\n"
        assert not (installed.project / ".hscaffold" / "backups").exists()

    @pytest.mark.parametrize("changed", [False, True])
    def test_the_exit_code_is_success_when_every_engine_file_was_removed(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole], changed: bool
    ) -> None:
        self._mark_team_owned(installed.project)
        if changed:
            (installed.project / UNMANAGED_PATH).write_bytes(b"changed by the team\n")
        console = console_for("y\n")
        code = asyncio.run(Uninstall(installed, AiToolScope.PROJECT, console=console).uninstall())
        assert code == ExitCode.SUCCESS
        output = output_of(console)
        assert f"Removed: {len(MANAGED_PATHS)} files. Kept: 0." in output
        assert f"Kept {UNMANAGED_PATH}" not in output

    def test_the_manifest_is_removed_when_only_team_owned_entries_are_left(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        self._mark_team_owned(installed.project)
        asyncio.run(Uninstall(installed, AiToolScope.PROJECT, console=console_for("y\n")).uninstall())
        assert not ManifestFile().location(installed.project).exists()

    def test_the_manifest_keeps_every_team_owned_entry_when_an_engine_file_is_kept(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        self._mark_team_owned(installed.project)
        (installed.project / "CLAUDE.md").write_bytes(b"# Edited by hand\n")
        code = asyncio.run(Uninstall(installed, AiToolScope.PROJECT, console=console_for("n\ny\n")).uninstall())
        assert code == ExitCode.FAILURE
        assert self._listed(installed.project) == sorted(["CLAUDE.md", *self.TEAM])

    def test_a_dry_run_with_team_owned_files_changes_nothing(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        self._mark_team_owned(installed.project)
        before = snapshot(installed.project)
        code = asyncio.run(Uninstall(installed, AiToolScope.PROJECT, dry_run=True, console=console_for("")).uninstall())
        assert code == ExitCode.SUCCESS
        assert snapshot(installed.project) == before
