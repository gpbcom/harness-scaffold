from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path
from typing import Callable, List, Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.module.board.branch.prune.prune import BranchPrune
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
def origin(tmp_path: Path) -> Path:
    return tmp_path / "origin.git"


@pytest.fixture
def trees(tmp_path: Path) -> Path:
    return tmp_path / "trees"


@pytest.fixture
def project(tmp_path: Path, origin: Path, trees: Path, git: Callable[..., str]) -> Path:
    """A repository with main and develop, a bare origin and these branches.

    feature/merged: an ancestor of develop, with a worktree.
    feature/T1.01: own commits of the done ticket T1.01, so abandoned, with a worktree.
    feature/billing: own commits and no ticket, so live.
    feature/T9.01: a ticket that is not done, so open.
    """
    root = SampleRepository().create(tmp_path)
    git(root, "branch", "-M", "main")
    git(root, "branch", "develop")

    def commit(name: str, message: str) -> None:
        (root / name).write_text(message + "\n", encoding="utf-8")
        git(root, "add", name)
        git(root, "commit", "-q", "-m", message)

    git(root, "switch", "-q", "-c", "feature/T1.01", "main")
    commit("t101.txt", "T1.01: Own work")
    git(root, "switch", "-q", "-c", "feature/billing", "main")
    commit("billing.txt", "Add billing")
    git(root, "switch", "-q", "-c", "feature/T9.01", "main")
    commit("t901.txt", "T9.01: Start")
    git(root, "switch", "-q", "develop")
    commit("develop.txt", "T1.01: Finish the first ticket")
    git(root, "branch", "feature/merged", "develop")
    git(root, "switch", "-q", "main")
    git(tmp_path, "init", "-q", "--bare", str(origin))
    git(root, "remote", "add", "origin", str(origin))
    git(root, "push", "-q", "origin", "--all")
    git(root, "fetch", "-q", "origin")
    git(root, "worktree", "add", "-q", str(trees / "T1.01"), "feature/T1.01")
    git(root, "worktree", "add", "-q", str(trees / "merged"), "feature/merged")
    (root / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
    return root


@pytest.fixture
def local_names(project: Path, git: Callable[..., str]) -> Callable[[], List[str]]:
    def names() -> List[str]:
        return git(project, "branch", "--format=%(refname:short)").splitlines()

    return names


@pytest.fixture
def origin_names(project: Path, origin: Path, git: Callable[..., str]) -> Callable[[], List[str]]:
    def names() -> List[str]:
        return git(origin, "branch", "--format=%(refname:short)").splitlines()

    return names


@pytest.fixture
def probe() -> TtyProbe:
    return TtyProbe(interactive=False)


@pytest.fixture
def prune(project: Path, probe: TtyProbe) -> Callable[..., ExitCode]:
    def run(
        host: Optional[GitHostAdapter] = None,
        dry_run: bool = False,
        rebase_live: bool = False,
        force: bool = False,
    ) -> ExitCode:
        console = TerminalConsole(probe=probe)
        return asyncio.run(
            BranchPrune(
                project, dry_run=dry_run, rebase_live=rebase_live, force=force, host=host, console=console
            ).prune()
        )

    return run
