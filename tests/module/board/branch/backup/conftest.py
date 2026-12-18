from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path
from typing import Callable, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.board.branch.enums import (
    BranchAction,
    BranchLocation,
    BranchReason,
    BranchVerdictKind,
)
from hscaffold.model.module.board.branch.verdict.verdict import BranchVerdict
from hscaffold.module.board.branch.backup.backup import BranchBackup
from hscaffold.module.board.branch.repository.repository import BranchRepository
from tests.core.git.sample_repository import SampleRepository


@pytest.fixture
def git() -> Callable[..., str]:
    """Return a function that runs Git in a folder and returns its standard output."""

    def run(folder: Path, *arguments: str) -> str:
        done = subprocess.run(["git", *arguments], cwd=folder, check=True, capture_output=True, text=True)
        return done.stdout

    return run


@pytest.fixture
def repository(tmp_path: Path, git: Callable[..., str]) -> Path:
    """Return a sample repository whose branches are main and develop."""
    root = SampleRepository().create(tmp_path)
    git(root, "branch", "-M", "main")
    git(root, "branch", "develop")
    return root


@pytest.fixture
def backup(repository: Path) -> BranchBackup:
    """Return the backup of the sample repository."""
    return BranchBackup(BranchRepository(repository))


@pytest.fixture
def common_folder(repository: Path, git: Callable[..., str]) -> Path:
    """Return the common Git folder of the sample repository."""
    return (repository / git(repository, "rev-parse", "--git-common-dir").strip()).resolve()


@pytest.fixture
def verdict() -> Callable[..., BranchVerdict]:
    """Return a function that builds a verdict to delete one branch."""

    def build(
        branch: str, location: BranchLocation = BranchLocation.LOCAL, worktree: Optional[Path] = None
    ) -> BranchVerdict:
        return BranchVerdict(
            branch=branch,
            location=location,
            verdict=BranchVerdictKind.MERGED,
            reason=BranchReason.ANCESTOR,
            base="develop",
            worktree=worktree,
            ticket=None,
            action=BranchAction.DELETE,
        )

    return build


@pytest.fixture
def branches(repository: Path, git: Callable[..., str]) -> List[str]:
    """Create two merged feature branches and return their names."""
    names = ["feature/one", "feature/two"]
    for name in names:
        git(repository, "branch", name)
    return names
