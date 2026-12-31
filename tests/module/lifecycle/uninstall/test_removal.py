from __future__ import annotations

import asyncio
from typing import Callable

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.uninstall.uninstall import Uninstall
from tests.module.lifecycle.uninstall.helpers import MANAGED_PATHS, UNMANAGED_PATH, output_of, snapshot


class TestUninstallRemoval:
    def test_a_confirmed_project_uninstall_removes_every_manifest_file_and_the_manifest(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        code = asyncio.run(Uninstall(installed, AiToolScope.PROJECT, console=console_for("y\n")).uninstall())
        assert code == ExitCode.SUCCESS
        for path in MANAGED_PATHS:
            assert not (installed.project / path).exists()
        assert not ManifestFile().location(installed.project).exists()

    def test_a_file_outside_the_manifest_is_kept_byte_for_byte_with_its_folder(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        asyncio.run(Uninstall(installed, AiToolScope.PROJECT, console=console_for("y\n")).uninstall())
        kept = installed.project / UNMANAGED_PATH
        assert kept.read_bytes() == b"my own notes\n"
        assert kept.parent.is_dir()

    def test_a_folder_left_empty_is_removed_and_the_root_is_kept(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        asyncio.run(Uninstall(installed, AiToolScope.PROJECT, console=console_for("y\n")).uninstall())
        assert not (installed.project / ".claude" / "agents").exists()
        assert installed.project.is_dir()

    def test_the_other_scope_and_harness_yaml_are_untouched(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        home_before = snapshot(installed.home)
        yaml_before = (installed.project / "harness.yaml").read_bytes()
        asyncio.run(Uninstall(installed, AiToolScope.PROJECT, console=console_for("y\n")).uninstall())
        assert snapshot(installed.home) == home_before
        assert (installed.project / "harness.yaml").read_bytes() == yaml_before

    def test_the_overrides_folder_is_kept_by_default(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        asyncio.run(Uninstall(installed, AiToolScope.PROJECT, console=console_for("y\n")).uninstall())
        assert (installed.project / ".hscaffold" / "overrides" / "CLAUDE.md").read_bytes() == b"# Mine\n"

    def test_the_overrides_folder_is_removed_when_purge_overrides_is_set(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        asyncio.run(
            Uninstall(installed, AiToolScope.PROJECT, purge_overrides=True, console=console_for("y\n")).uninstall()
        )
        assert not (installed.project / ".hscaffold" / "overrides").exists()

    def test_the_global_scope_is_removed_from_the_home_folder_only(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        project_before = snapshot(installed.project)
        code = asyncio.run(Uninstall(installed, AiToolScope.GLOBAL, console=console_for("y\n")).uninstall())
        assert code == ExitCode.SUCCESS
        assert not ManifestFile().location(installed.home).exists()
        assert snapshot(installed.project) == project_before

    def test_a_dry_run_removes_nothing_and_lists_the_files(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        console = console_for("")
        before = snapshot(installed.project)
        code = asyncio.run(Uninstall(installed, AiToolScope.PROJECT, dry_run=True, console=console).uninstall())
        assert code == ExitCode.SUCCESS
        assert snapshot(installed.project) == before
        assert "CLAUDE.md" in output_of(console)

    @pytest.mark.parametrize("assume_yes", [True, False])
    def test_a_second_run_says_nothing_is_installed_and_changes_nothing(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole], assume_yes: bool
    ) -> None:
        asyncio.run(Uninstall(installed, AiToolScope.PROJECT, assume_yes=True, console=console_for()).uninstall())
        after_first = snapshot(installed.project)
        console = console_for("", interactive=assume_yes)
        code = asyncio.run(
            Uninstall(installed, AiToolScope.PROJECT, assume_yes=assume_yes, console=console).uninstall()
        )
        assert code == ExitCode.SUCCESS
        assert "Nothing is installed in the project scope." in output_of(console)
        assert snapshot(installed.project) == after_first
