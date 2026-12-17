from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from tests.module.lifecycle.doctor.helpers import HARNESS_YAML, install


@pytest.fixture
def roots(tmp_path: Path) -> ScopeRoots:
    project = tmp_path / "project"
    home = tmp_path / "home"
    project.mkdir()
    home.mkdir()
    return ScopeRoots(project=project, home=home)


@pytest.fixture
def healthy(roots: ScopeRoots) -> ScopeRoots:
    """A project with its harness.yaml and its project scope installed."""
    (roots.project / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
    install(roots.project, AiToolScope.PROJECT)
    return roots


@pytest.fixture
def both_scopes(healthy: ScopeRoots) -> ScopeRoots:
    """A healthy project whose global scope is installed too, with one file in common."""
    install(healthy.home, AiToolScope.GLOBAL, {"CLAUDE.md": b"# Project\n", "global.md": b"# Global\n"})
    return healthy
