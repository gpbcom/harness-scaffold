from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.model.module.lifecycle.root.roots import ScopeRoots


@pytest.fixture
def roots(tmp_path: Path) -> ScopeRoots:
    project = tmp_path / "project"
    home = tmp_path / "home"
    project.mkdir()
    home.mkdir()
    return ScopeRoots(project=project, home=home)


@pytest.fixture(autouse=True)
def moved_home(roots: ScopeRoots, monkeypatch: pytest.MonkeyPatch) -> None:
    """Move the current folder and the home to real folders of the test, so that no real file is touched."""
    monkeypatch.chdir(roots.project)
    monkeypatch.setenv("HOME", str(roots.home))
    monkeypatch.setenv("USERPROFILE", str(roots.home))
    monkeypatch.setenv("APPDATA", str(roots.home / "AppData" / "Roaming"))
