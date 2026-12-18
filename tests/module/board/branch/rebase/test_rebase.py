from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.board.branch.enums import BranchAction, BranchLocation, BranchReason, BranchVerdictKind
from hscaffold.model.module.board.branch.verdict.verdict import BranchVerdict
from hscaffold.module.board.branch.rebase.rebase import BranchRebase
from hscaffold.module.board.branch.repository.repository import BranchRepository


class TestRebase:
    def _rebase(self, root: Path, verdicts: List[BranchVerdict]) -> bool:
        subject = BranchRebase(BranchRepository(root), TerminalConsole())
        return asyncio.run(subject.rebase(verdicts, "develop", "develop"))

    def _behind(self, repository: Path, git: Callable[..., str], commit: Callable[..., str], branch: str) -> str:
        git(repository, "branch", branch, "main")
        git(repository, "checkout", "-q", branch)
        own = commit(repository, f"{branch.replace('/', '-')}.txt", "own\n")
        git(repository, "checkout", "-q", "develop")
        commit(repository, "base.txt", "base\n")
        git(repository, "checkout", "-q", "main")
        return own

    def test_a_live_branch_behind_the_base_is_rebased_and_keeps_its_commit(
        self,
        repository: Path,
        git: Callable[..., str],
        commit: Callable[..., str],
        verdict: Callable[..., BranchVerdict],
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        self._behind(repository, git, commit, "feature/x")
        assert self._rebase(repository, [verdict("feature/x")]) is True
        git(repository, "merge-base", "--is-ancestor", "develop", "feature/x")
        assert git(repository, "log", "--format=%s", "develop..feature/x") == "Add feature-x.txt"
        assert "Rebased feature/x onto develop." in capsys.readouterr().out

    def test_the_main_checkout_does_not_change(
        self,
        repository: Path,
        git: Callable[..., str],
        commit: Callable[..., str],
        verdict: Callable[..., BranchVerdict],
    ) -> None:
        self._behind(repository, git, commit, "feature/x")
        head = git(repository, "rev-parse", "HEAD")
        index = git(repository, "ls-files", "-s")
        files = sorted(path.name for path in repository.iterdir())
        self._rebase(repository, [verdict("feature/x")])
        assert git(repository, "rev-parse", "HEAD") == head
        assert git(repository, "branch", "--show-current") == "main"
        assert git(repository, "ls-files", "-s") == index
        assert git(repository, "status", "--porcelain") == ""
        assert sorted(path.name for path in repository.iterdir()) == files

    def test_a_live_branch_in_a_clean_linked_worktree_is_rebased_there(
        self,
        repository: Path,
        git: Callable[..., str],
        commit: Callable[..., str],
        verdict: Callable[..., BranchVerdict],
        tmp_path: Path,
    ) -> None:
        self._behind(repository, git, commit, "feature/x")
        linked = tmp_path / "linked"
        git(repository, "worktree", "add", "-q", str(linked), "feature/x")
        assert self._rebase(repository, [verdict("feature/x", worktree=linked)]) is True
        git(linked, "merge-base", "--is-ancestor", "develop", "HEAD")
        assert git(linked, "rev-parse", "HEAD") == git(repository, "rev-parse", "feature/x")
        assert (linked / "feature-x.txt").read_text(encoding="utf-8") == "own\n"
        assert git(linked, "status", "--porcelain") == ""

    def test_a_branch_already_on_top_of_the_base_keeps_its_commit(
        self,
        repository: Path,
        git: Callable[..., str],
        commit: Callable[..., str],
        verdict: Callable[..., BranchVerdict],
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        git(repository, "checkout", "-q", "-b", "feature/x", "develop")
        own = commit(repository, "x.txt", "own\n")
        git(repository, "checkout", "-q", "main")
        assert self._rebase(repository, [verdict("feature/x")]) is True
        assert git(repository, "rev-parse", "feature/x") == own
        assert "feature/x is already on top of develop." in capsys.readouterr().out

    def test_a_worktree_with_uncommitted_work_is_skipped_with_its_files_untouched(
        self,
        repository: Path,
        git: Callable[..., str],
        commit: Callable[..., str],
        verdict: Callable[..., BranchVerdict],
        tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        own = self._behind(repository, git, commit, "feature/x")
        linked = tmp_path / "linked"
        git(repository, "worktree", "add", "-q", str(linked), "feature/x")
        (linked / "feature-x.txt").write_text("edited\n", encoding="utf-8")
        (linked / "new.txt").write_text("new\n", encoding="utf-8")
        assert self._rebase(repository, [verdict("feature/x", worktree=linked)]) is True
        assert git(repository, "rev-parse", "feature/x") == own
        assert (linked / "feature-x.txt").read_text(encoding="utf-8") == "edited\n"
        assert (linked / "new.txt").read_text(encoding="utf-8") == "new\n"
        assert "Left feature/x as it is: its worktree holds uncommitted work." in capsys.readouterr().out

    def test_a_remote_verdict_is_skipped(
        self,
        repository: Path,
        git: Callable[..., str],
        commit: Callable[..., str],
        verdict: Callable[..., BranchVerdict],
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        own = self._behind(repository, git, commit, "feature/x")
        assert self._rebase(repository, [verdict("feature/x", location=BranchLocation.REMOTE)]) is True
        assert git(repository, "rev-parse", "feature/x") == own
        assert "Left feature/x as it is: it has no local copy." in capsys.readouterr().out

    @pytest.mark.parametrize(
        ("action", "kind", "reason"),
        [
            (BranchAction.DELETE, BranchVerdictKind.MERGED, BranchReason.ANCESTOR),
            (BranchAction.DELETE, BranchVerdictKind.ABANDONED, BranchReason.SUPERSEDED),
            (BranchAction.NONE, BranchVerdictKind.KEEP, BranchReason.PROTECTED),
        ],
    )
    def test_a_verdict_whose_action_is_not_rebase_is_ignored(
        self,
        repository: Path,
        git: Callable[..., str],
        commit: Callable[..., str],
        verdict: Callable[..., BranchVerdict],
        action: BranchAction,
        kind: BranchVerdictKind,
        reason: BranchReason,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        own = self._behind(repository, git, commit, "feature/x")
        assert self._rebase(repository, [verdict("feature/x", action=action, kind=kind, reason=reason)]) is True
        assert git(repository, "rev-parse", "feature/x") == own
        assert "feature/x" not in capsys.readouterr().out

    def test_nothing_is_pushed(
        self,
        repository: Path,
        git: Callable[..., str],
        commit: Callable[..., str],
        verdict: Callable[..., BranchVerdict],
        tmp_path: Path,
    ) -> None:
        origin = tmp_path / "origin.git"
        git(tmp_path, "init", "-q", "--bare", str(origin))
        git(repository, "remote", "add", "origin", str(origin))
        own = self._behind(repository, git, commit, "feature/x")
        git(repository, "push", "-q", "origin", "feature/x")
        self._rebase(repository, [verdict("feature/x")])
        assert git(origin, "rev-parse", "feature/x") == own
        assert git(repository, "rev-parse", "feature/x") != own
