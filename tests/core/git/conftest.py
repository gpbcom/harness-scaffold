from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.core.git.sample_repository import SampleRepository


@pytest.fixture
def sample_repository(tmp_path: Path) -> Path:
    return SampleRepository().create(tmp_path)
