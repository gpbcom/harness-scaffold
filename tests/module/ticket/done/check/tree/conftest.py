from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.core.git.sample_repository import SampleRepository


@pytest.fixture
def repository(tmp_path: Path) -> Path:
    checkout = SampleRepository().create(tmp_path)
    origin = tmp_path / "origin.git"
    for arguments, cwd in (
        (["branch", "-M", "develop"], checkout),
        (["init", "-q", "--bare", "--initial-branch=develop", str(origin)], tmp_path),
        (["remote", "add", "origin", str(origin)], checkout),
        (["push", "-q", "origin", "develop"], checkout),
        (["fetch", "-q", "origin"], checkout),
        (["branch", "--set-upstream-to=origin/develop", "develop"], checkout),
        (["checkout", "-q", "-b", "feature/tickets"], checkout),
    ):
        subprocess.run(["git", *arguments], cwd=cwd, check=True, capture_output=True)
    return checkout
