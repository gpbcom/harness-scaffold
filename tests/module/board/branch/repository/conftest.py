from __future__ import annotations

# Standard library imports
import os
import subprocess
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from tests.core.git.sample_repository import SampleRepository


@pytest.fixture
def git() -> Callable[..., str]:
    environment = {
        **os.environ,
        "GIT_AUTHOR_NAME": "Sample Author",
        "GIT_AUTHOR_EMAIL": "sample@example.com",
        "GIT_COMMITTER_NAME": "Sample Author",
        "GIT_COMMITTER_EMAIL": "sample@example.com",
    }

    def run(cwd: Path, *arguments: str) -> str:
        result = subprocess.run(
            ["git", *arguments], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8", env=environment
        )
        return result.stdout.strip()

    return run


@pytest.fixture
def repository(tmp_path: Path, git: Callable[..., str]) -> Path:
    folder = SampleRepository().create(tmp_path)
    git(folder, "branch", "-M", "main")
    git(folder, "branch", "develop")
    return folder


@pytest.fixture
def remote(tmp_path: Path, repository: Path, git: Callable[..., str]) -> Path:
    bare = tmp_path / "remote é.git"
    bare.mkdir()
    git(bare, "init", "-q", "--bare", "--initial-branch=main")
    git(repository, "remote", "add", "origin", str(bare))
    git(repository, "push", "-q", "origin", "main", "develop")
    git(repository, "fetch", "-q", "origin")
    return bare


@pytest.fixture
def shallow_clone(tmp_path: Path, remote: Path, git: Callable[..., str]) -> Path:
    target = tmp_path / "shallow clone"
    git(tmp_path, "clone", "-q", "--depth", "1", "--single-branch", "--branch", "main", remote.as_uri(), str(target))
    return target


@pytest.fixture
def other_clone(tmp_path: Path, remote: Path, git: Callable[..., str]) -> Path:
    target = tmp_path / "other clone"
    git(tmp_path, "clone", "-q", remote.as_uri(), str(target))
    return target
