from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.module.adoption.screen.spec.drawing.drawing.helpers import DrawingProject


@pytest.fixture
def project(tmp_path: Path) -> DrawingProject:
    return DrawingProject(tmp_path)
