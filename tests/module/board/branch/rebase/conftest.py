from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path
from typing import Callable, Optional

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
from tests.core.git.sample_repository import SampleRepository


@pytest.fixture
def git() -> Callable[..., str]:
    def run(folder: Path, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=folder, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        return done.stdout.strip()

    return run


@pytest.fixture
def repository(tmp_path: Path, git: Callable[..., str]) -> Path:
    root = SampleRepository().create(tmp_path)
    git(root, "branch", "-M", "main")
    git(root, "branch", "develop")
    return root


@pytest.fixture
def commit(git: Callable[..., str]) -> Callable[..., str]:
    """Write one file in a folder, commit it there, and return the new commit."""

    def run(folder: Path, name: str, text: str) -> str:
        (folder / name).write_text(text, encoding="utf-8")
        git(folder, "add", name)
        git(folder, "commit", "-q", "-m", f"Add {name}")
        return git(folder, "rev-parse", "HEAD")

    return run


@pytest.fixture
def verdict() -> Callable[..., BranchVerdict]:
    def build(
        branch: str,
        location: BranchLocation = BranchLocation.LOCAL,
        action: BranchAction = BranchAction.REBASE,
        kind: BranchVerdictKind = BranchVerdictKind.LIVE,
        worktree: Optional[Path] = None,
        reason: BranchReason = BranchReason.OWN_COMMITS,
    ) -> BranchVerdict:
        return BranchVerdict(
            branch=branch,
            location=location,
            verdict=kind,
            reason=reason,
            base="develop",
            worktree=worktree,
            ticket=None,
            action=action,
        )

    return build
