from __future__ import annotations

import asyncio
from typing import Callable

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.exception import SELifecycleDogfoodingOff
from hscaffold.module.lifecycle.uninstall.uninstall import Uninstall
from tests.module.lifecycle.uninstall.helpers import snapshot


def name_project(roots: ScopeRoots, name: str) -> None:
    (roots.project / "pyproject.toml").write_text(f'[project]\nname = "{name}"\nversion = "1.0.0"\n', encoding="utf-8")


class TestUninstallDogfooding:
    def test_the_engine_s_own_repository_is_refused_and_nothing_is_removed(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        name_project(installed, "harness-scaffold")
        before = snapshot(installed.project)
        with pytest.raises(SELifecycleDogfoodingOff) as raised:
            asyncio.run(Uninstall(installed, AiToolScope.PROJECT, assume_yes=True, console=console_for()).uninstall())
        assert SELifecycleDogfoodingOff.EXIT_CODE == ExitCode.FAILURE
        assert "harness-scaffold" in raised.value.cause
        assert "dogfooding" in raised.value.cause
        assert snapshot(installed.project) == before

    def test_another_project_is_not_affected(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        name_project(installed, "acme-api")
        result = asyncio.run(
            Uninstall(installed, AiToolScope.PROJECT, assume_yes=True, console=console_for()).uninstall()
        )
        assert result == ExitCode.SUCCESS
        assert not (installed.project / "CLAUDE.md").exists()
