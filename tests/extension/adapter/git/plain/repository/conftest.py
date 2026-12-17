from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.extension.adapter.git.helpers import Pair, git


def configure(folder: Path) -> None:
    for key, value in (
        ("user.name", "Sample Author"),
        ("user.email", "sample@example.com"),
        ("core.autocrlf", "false"),
        ("commit.gpgsign", "false"),
    ):
        git(folder, "config", key, value)


@pytest.fixture
def bare(tmp_path: Path) -> Path:
    folder = tmp_path / "remote.git"
    folder.mkdir()
    git(folder, "init", "-q", "--bare", "--initial-branch=main")
    return folder


@pytest.fixture
def pair(tmp_path: Path, bare: Path) -> Pair:
    clone = tmp_path / "clone"
    clone.mkdir()
    git(clone, "init", "-q", "--initial-branch=main")
    configure(clone)
    git(clone, "remote", "add", "origin", str(bare))
    git(clone, "commit", "-q", "--allow-empty", "-m", "first")
    git(clone, "branch", "develop")
    git(clone, "push", "-q", "origin", "main", "develop")
    return Pair(origin=bare, clone=clone)


@pytest.fixture
def lonely(tmp_path: Path) -> Path:
    folder = tmp_path / "lonely"
    folder.mkdir()
    git(folder, "init", "-q", "--initial-branch=main")
    configure(folder)
    git(folder, "commit", "-q", "--allow-empty", "-m", "first")
    return folder


@pytest.fixture
def not_a_repository(tmp_path: Path) -> Path:
    folder = tmp_path / "plain-folder"
    folder.mkdir()
    return folder
