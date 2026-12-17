from __future__ import annotations

from pathlib import Path
from typing import Callable

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from tests.module.lifecycle.tty import TtyProbe
from tests.module.lifecycle.uninstall.helpers import HARNESS_YAML, UNMANAGED_PATH, install


@pytest.fixture
def roots(tmp_path: Path) -> ScopeRoots:
    project = tmp_path / "project"
    home = tmp_path / "home"
    project.mkdir()
    home.mkdir()
    return ScopeRoots(project=project, home=home)


@pytest.fixture
def installed(roots: ScopeRoots) -> ScopeRoots:
    """Both scopes installed, with harness.yaml, an override and a file the manifest does not name."""
    install(roots.project, AiToolScope.PROJECT)
    install(roots.home, AiToolScope.GLOBAL)
    (roots.project / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
    override = roots.project / ".hscaffold" / "overrides" / "CLAUDE.md"
    override.parent.mkdir(parents=True, exist_ok=True)
    override.write_bytes(b"# Mine\n")
    (roots.project / UNMANAGED_PATH).write_bytes(b"my own notes\n")
    return roots


@pytest.fixture
def console_for() -> Callable[..., TerminalConsole]:
    def build(answers: str = "", interactive: bool = True) -> TerminalConsole:
        return TerminalConsole(probe=TtyProbe(answers=answers, interactive=interactive))

    return build
