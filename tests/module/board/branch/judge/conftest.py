from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.module.board.branch.judge.judge import BranchJudge
from hscaffold.module.board.branch.repository.repository import BranchRepository
from tests.core.git.sample_repository import SampleRepository


@pytest.fixture
def repository(tmp_path: Path) -> Path:
    root = SampleRepository().create(tmp_path)
    for arguments in (["branch", "-M", "main"], ["branch", "develop"]):
        subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True)
    return root


@pytest.fixture
def git(repository: Path) -> Callable[..., str]:
    def run(*arguments: str) -> str:
        done = subprocess.run(["git", *arguments], cwd=repository, check=True, capture_output=True, text=True)
        return done.stdout.strip()

    return run


@pytest.fixture
def commit(repository: Path, git: Callable[..., str]) -> Callable[[str, str], str]:
    def make(name: str, subject: str) -> str:
        (repository / name).write_text(f"{subject}\n", encoding="utf-8")
        git("add", "-A")
        git("commit", "-q", "-m", subject)
        return git("rev-parse", "HEAD")

    return make


@pytest.fixture
def judge(repository: Path) -> BranchJudge:
    return BranchJudge(BranchRepository(repository), GitConfig(host=GitHost.PLAIN), "develop", "develop")
