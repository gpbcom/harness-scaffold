from __future__ import annotations

from pathlib import Path

import pytest

from tests.module.adoption.install.install.helpers import a_project


@pytest.fixture(autouse=True)
def a_person_at_the_keyboard(monkeypatch: pytest.MonkeyPatch, home: Path) -> None:
    """Clear the variable an agent sets, and keep every run out of the real home folder."""
    monkeypatch.delenv("HSCAFFOLD_AGENT", raising=False)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))


@pytest.fixture
def home(tmp_path: Path) -> Path:
    folder = tmp_path / "home"
    folder.mkdir()
    return folder


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return a_project(tmp_path / "demo")
