from __future__ import annotations

# Standard library imports
from functools import partial
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from tests.module.board.view.view.helpers import BoardViewProject
from tests.module.board.view.view.stand_in_host import PullRequestHost
from tests.module.board.view.view.stand_in_tool import ListingTool


@pytest.fixture
def make_project(tmp_path: Path) -> Callable[..., BoardViewProject]:
    return partial(BoardViewProject, tmp_path)


@pytest.fixture
def tool() -> ListingTool:
    return ListingTool()


@pytest.fixture
def host(tmp_path: Path) -> PullRequestHost:
    return PullRequestHost(tmp_path / "project")
