from __future__ import annotations

# Standard library imports
import shutil
from pathlib import Path
from typing import Callable, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from tests.module.ticket.done.check.helpers import a_project as a_done_project
from tests.module.ticket.finish.finish.helpers import a_project as a_finish_project
from tests.module.ticket.review.review.helpers import a_repository
from tests.module.ticket.run.helpers import a_ready_repository, a_task


@pytest.fixture(autouse=True)
def git_is_installed() -> None:
    if shutil.which("git") is None:
        pytest.skip("git is not on the PATH of this machine.")


@pytest.fixture
def done_project(tmp_path: Path) -> Path:
    """A ticket whose own files are ``src/feature.py`` and ``tests/test_feature.py``, not written yet."""
    return a_done_project(tmp_path)


@pytest.fixture
def review_project(tmp_path: Path) -> Path:
    """A ticket with an approved plan and its progress file, ready to be reviewed."""
    return a_repository(tmp_path)


@pytest.fixture
def run_tasks() -> List[PlanTask]:
    return [
        a_task("K01", agent="test-writer", files=["tests/test_new.py"]),
        a_task("K02", agent="implementer", depends_on=["K01"], files=["src/new.py"]),
    ]


@pytest.fixture
def run_project(tmp_path: Path, run_tasks: List[PlanTask]) -> Path:
    """A ticket with an approved plan of two tasks, ready to run."""
    return a_ready_repository(tmp_path, run_tasks)


@pytest.fixture
def finish_project(tmp_path: Path) -> Callable[[], Tuple[Path, HarnessConfig]]:
    """A complete ticket with its push approved and its own files uncommitted, beside a bare ``origin``."""
    return lambda: a_finish_project(tmp_path)
