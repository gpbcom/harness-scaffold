from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.exception import SELifecyclePathOutsideScope, SELifecycleScopeMissing
from hscaffold.module.lifecycle.uninstall.uninstall import Uninstall
from tests.module.lifecycle.uninstall.helpers import install, snapshot


class TestUninstallRefusals:
    def test_a_missing_scope_is_refused_with_the_installed_scopes(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        before = snapshot(installed.project)
        with pytest.raises(SELifecycleScopeMissing) as raised:
            asyncio.run(Uninstall(installed, None, assume_yes=True, console=console_for()).uninstall())
        assert "project" in raised.value.cause
        assert "global" in raised.value.cause
        assert "--scope" in raised.value.action
        assert snapshot(installed.project) == before

    def test_a_missing_scope_exits_with_usage(self) -> None:
        assert SELifecycleScopeMissing.EXIT_CODE == ExitCode.USAGE

    def test_a_missing_scope_with_nothing_installed_says_so(
        self, roots: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        with pytest.raises(SELifecycleScopeMissing) as raised:
            asyncio.run(Uninstall(roots, None, console=console_for()).uninstall())
        assert "No scope is installed." in raised.value.cause

    def test_a_manifest_entry_that_leaves_the_root_through_a_link_is_refused_and_nothing_is_removed(
        self, roots: ScopeRoots, tmp_path: Path, console_for: Callable[..., TerminalConsole]
    ) -> None:
        outside = tmp_path / "outside"
        outside.mkdir()
        (roots.project / ".claude").mkdir()
        (roots.project / ".claude" / "escape").symlink_to(outside, target_is_directory=True)
        install(roots.project, AiToolScope.PROJECT, ["CLAUDE.md", ".claude/escape/victim.md"])
        assert (outside / "victim.md").is_file()
        before = snapshot(roots.project)
        outside_before = snapshot(outside)
        with pytest.raises(SELifecyclePathOutsideScope) as raised:
            asyncio.run(Uninstall(roots, AiToolScope.PROJECT, assume_yes=True, console=console_for()).uninstall())
        assert "victim.md" in raised.value.cause
        assert (outside / "victim.md").is_file()
        assert snapshot(outside) == outside_before
        assert snapshot(roots.project) == before

    def test_a_path_outside_the_root_gives_a_failing_exit_code(self) -> None:
        assert SELifecyclePathOutsideScope.EXIT_CODE != ExitCode.SUCCESS
