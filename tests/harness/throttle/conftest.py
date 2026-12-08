from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Iterator

# Third-party imports
import pytest

# First-party imports
from tests.harness.throttle.helpers import kill_holders


@pytest.fixture
def base(tmp_path: Path) -> Iterator[Path]:
    """Give a test its own throttle folder, and kill the holders it leaves running."""
    yield tmp_path / "throttle"
    kill_holders(tmp_path / "throttle")
