from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Callable, List

import pytest
from typer.testing import CliRunner, Result

from hscaffold.command.hscaffold import HscaffoldCommand
from tests.core.git.sample_repository import SampleRepository

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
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
"""
OPEN_BRANCH = "feature/T9.01"
MERGED_BRANCH = "feature/shipped-work"
LIVE_BRANCH = "feature/own-work"


@pytest.fixture
def git() -> Callable[..., str]:
    def run(repository: Path, *arguments: str) -> str:
        done = subprocess.run(["git", *arguments], cwd=repository, check=True, capture_output=True, text=True)
        return done.stdout

    return run


@pytest.fixture
def repository(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, git: Callable[..., str]) -> Path:
    root = SampleRepository().create(tmp_path)
    git(root, "branch", "-M", "main")
    git(root, "branch", "develop")
    (root / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
    for branch, base in ((MERGED_BRANCH, "main"), (LIVE_BRANCH, "main"), (OPEN_BRANCH, "main")):
        git(root, "checkout", "-q", "-b", branch, base)
        name = branch.split("/")[-1]
        (root / f"{name}.txt").write_text(f"work of {branch}\n", encoding="utf-8")
        git(root, "add", f"{name}.txt")
        git(root, "commit", "-q", "-m", f"Work of {branch}")
    git(root, "checkout", "-q", "main")
    git(root, "branch", "-f", "develop", MERGED_BRANCH)
    monkeypatch.chdir(root)
    return root


@pytest.fixture
def branches(git: Callable[..., str]) -> Callable[[Path], List[str]]:
    def listing(root: Path) -> List[str]:
        return git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads").split()

    return listing


@pytest.fixture
def invoke() -> Callable[[List[str]], Result]:
    def run(arguments: List[str]) -> Result:
        application = HscaffoldCommand().application()
        return CliRunner().invoke(application, arguments, prog_name="hscaffold", env=ENVIRONMENT, input="")

    return run


@pytest.fixture
def verdict_line() -> Callable[[str, str], str]:
    def find(output: str, branch: str) -> str:
        lines = [line for line in output.splitlines() if branch in line]
        assert lines, f"{branch} is not in the output:\n{output}"
        return lines[0].lower()

    return find
