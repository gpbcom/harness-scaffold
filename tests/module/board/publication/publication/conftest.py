from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Callable, List

import pytest

from tests.core.git.sample_repository import SampleRepository
from tests.module.lifecycle.tty import TtyProbe

HARNESS_YAML = """\
project:
  name: demo
languages: [python]
git:
  host: plain
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  tickets: true
  specs: true
  board: true
"""


@pytest.fixture
def git() -> Callable[..., str]:
    def run(cwd: Path, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        return done.stdout.strip()

    return run


@pytest.fixture
def remote(tmp_path: Path) -> Path:
    return tmp_path / "remote.git"


@pytest.fixture
def project(tmp_path: Path, remote: Path, git: Callable[..., str]) -> Path:
    """A repository with ``main`` and ``develop``, both held by a bare ``origin``, and a ``harness.yaml``."""
    root = SampleRepository().create(tmp_path)
    git(root, "branch", "-M", "main")
    (root / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
    git(root, "add", "harness.yaml")
    git(root, "commit", "-q", "-m", "Configure the harness")
    git(root, "branch", "develop")
    git(tmp_path, "init", "-q", "--bare", str(remote))
    git(root, "remote", "add", "origin", str(remote))
    git(root, "push", "-q", "origin", "main", "develop")
    return root


@pytest.fixture
def remote_branches(remote: Path, git: Callable[..., str]) -> Callable[[], List[str]]:
    def listing() -> List[str]:
        return sorted(git(remote, "for-each-ref", "--format=%(refname:short)", "refs/heads").split())

    return listing


@pytest.fixture
def on_branch(project: Path, git: Callable[..., str]) -> Callable[[str], None]:
    """Switch the repository to a branch, creating it with one commit of its own when it does not exist."""

    def switch(branch: str) -> None:
        if git(project, "branch", "--list", branch):
            git(project, "switch", "-q", branch)
            return
        git(project, "switch", "-q", "-c", branch)
        (project / "work.txt").write_text(f"work of {branch}\n", encoding="utf-8")
        git(project, "add", "work.txt")
        git(project, "commit", "-q", "-m", f"Work of {branch}")

    return switch


@pytest.fixture
def probe() -> TtyProbe:
    return TtyProbe()


@pytest.fixture
def words(probe: TtyProbe) -> Callable[[], str]:
    def read() -> str:
        return " ".join(probe.output.getvalue().split())

    return read
