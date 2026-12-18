from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from tests.core.git.sample_repository import SampleRepository

Git = Callable[..., str]

HARNESS = """project:
  name: demo
languages:
  - python
git:
  host: plain
project-management:
  tool: none
ai-tools: []
"""


@pytest.fixture
def git() -> Git:
    def run(folder: Path, *arguments: str) -> str:
        done = subprocess.run(
            ["git", "-c", "user.name=Sample Author", "-c", "user.email=sample@example.com", *arguments],
            cwd=folder,
            check=True,
            capture_output=True,
            text=True,
        )
        return done.stdout.strip()

    return run


@pytest.fixture
def repository(tmp_path: Path, git: Git) -> Path:
    folder = SampleRepository().create(tmp_path)
    git(folder, "branch", "-M", "main")
    git(folder, "branch", "develop")
    return folder


@pytest.fixture
def config(tmp_path: Path) -> HarnessConfig:
    path = tmp_path / "harness.yaml"
    path.write_text(HARNESS, encoding="utf-8")
    return HarnessConfigFile().load(path)


@pytest.fixture
def origin(tmp_path: Path, repository: Path, git: Git) -> Path:
    bare = tmp_path / "origin.git"
    git(tmp_path, "init", "-q", "--bare", str(bare))
    git(repository, "remote", "add", "origin", str(bare))
    git(repository, "push", "-q", "origin", "main", "develop")
    git(repository, "fetch", "-q", "origin")
    return bare


@pytest.fixture
def plain(config: HarnessConfig, repository: Path) -> PlainGitAdapter:
    return PlainGitAdapter(config.git, root=repository)
