from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    """Give the empty folder a sample project is built in."""
    return tmp_path
