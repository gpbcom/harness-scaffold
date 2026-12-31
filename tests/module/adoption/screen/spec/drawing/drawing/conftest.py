from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.module.adoption.screen.spec.drawing.drawing.helpers import DrawingProject


@pytest.fixture(autouse=True)
def _private_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep the throttle, the credit and the journal of the drawing runs under ``tmp_path``."""
    folder = tmp_path / "user-home"
    folder.mkdir()
    monkeypatch.setenv("HOME", str(folder))
    monkeypatch.setenv("USERPROFILE", str(folder))


@pytest.fixture
def project(tmp_path: Path) -> DrawingProject:
    return DrawingProject(tmp_path)
