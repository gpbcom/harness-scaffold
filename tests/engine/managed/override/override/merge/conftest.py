from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.override.override import OverrideFolder


@pytest.fixture
def merge(tmp_path: Path) -> OverrideFolder:
    return OverrideFolder(tmp_path)
