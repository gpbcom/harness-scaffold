from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """Give the project's root."""
    return tmp_path


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    """Give the folder that holds ``approvals.json``."""
    path = tmp_path / "docs" / "tickets" / "T6.11"
    path.mkdir(parents=True)
    return path
