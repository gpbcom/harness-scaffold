from __future__ import annotations

# Standard library imports
from functools import partial
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from tests.module.board.activity.activity.helpers import TeamProject


@pytest.fixture
def make_project(tmp_path: Path) -> Callable[..., TeamProject]:
    return partial(TeamProject, tmp_path)
