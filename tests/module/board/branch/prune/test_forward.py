from __future__ import annotations

import os
from pathlib import Path
from typing import Callable, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.branch.forward.forward import BranchForward
from tests.module.lifecycle.tty import TtyProbe


class TestBranchPruneForward:
    """The main checkout is on ``feature/tickets``, cut from ``main``, so one commit behind ``develop``."""

    BRANCH = "feature/tickets"

    @pytest.fixture(autouse=True)
    def private_environment(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")

    @pytest.fixture
    def shared(self, project: Path, git: Callable[..., str]) -> Path:
        git(project, "switch", "-q", "-c", self.BRANCH, "main")
        return project

    def _long_lived(self, git: Callable[..., str], project: Path, origin: Path) -> Tuple[str, ...]:
        return tuple(
            git(folder, "rev-parse", f"refs/heads/{name}")
            for folder in (project, origin)
            for name in ("main", "develop")
        )

    def _refs(self, git: Callable[..., str], project: Path, origin: Path) -> Tuple[str, ...]:
        listed = tuple(git(folder, "for-each-ref", "--format=%(refname) %(objectname)") for folder in (project, origin))
        return (*listed, git(project, "rev-parse", "HEAD"))

    def test_the_checked_out_work_branch_with_no_commit_of_its_own_ends_at_develop(
        self, shared: Path, probe: TtyProbe, git: Callable[..., str], prune: Callable[..., ExitCode]
    ) -> None:
        develop = git(shared, "rev-parse", "develop")

        code = prune(rebase_live=True)

        assert code == ExitCode.SUCCESS
        assert git(shared, "branch", "--show-current") == self.BRANCH
        assert git(shared, "rev-parse", f"refs/heads/{self.BRANCH}") == develop
        expected = BranchForward.FORWARDED.format(branch=self.BRANCH, base="develop")
        assert " ".join(expected.split()) in " ".join(probe.output.getvalue().split())

    def test_main_and_develop_never_move_locally_or_on_origin(
        self, shared: Path, origin: Path, git: Callable[..., str], prune: Callable[..., ExitCode]
    ) -> None:
        before = self._long_lived(git, shared, origin)

        prune(rebase_live=True)

        assert self._long_lived(git, shared, origin) == before
        assert git(shared, "rev-parse", "HEAD") == git(shared, "rev-parse", "develop")

    def test_a_dry_run_moves_no_ref(
        self, shared: Path, origin: Path, git: Callable[..., str], prune: Callable[..., ExitCode]
    ) -> None:
        before = self._refs(git, shared, origin)

        code = prune(dry_run=True, rebase_live=True)

        assert code == ExitCode.SUCCESS
        assert self._refs(git, shared, origin) == before

    def test_without_rebase_live_the_work_branch_is_not_fast_forwarded(
        self, shared: Path, git: Callable[..., str], prune: Callable[..., ExitCode]
    ) -> None:
        tip = git(shared, "rev-parse", "HEAD")

        code = prune()

        assert code == ExitCode.SUCCESS
        assert git(shared, "rev-parse", f"refs/heads/{self.BRANCH}") == tip
