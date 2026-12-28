from __future__ import annotations

# Standard library imports
import shutil
from pathlib import Path
from typing import Callable, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from tests.module.ticket.run.helpers import a_ready_repository


@pytest.fixture(autouse=True)
def git_tool() -> None:
    if shutil.which("git") is None:
        pytest.skip("The git tool is missing.")


@pytest.fixture
def sample_project(tmp_path: Path) -> Callable[[List[PlanTask]], Path]:
    """Give a maker of one Git project holding the approved plan of the given tasks."""

    def make(tasks: List[PlanTask]) -> Path:
        return a_ready_repository(tmp_path, tasks)

    return make
