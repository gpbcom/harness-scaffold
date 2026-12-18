from __future__ import annotations

import shlex
import subprocess
from pathlib import Path
from typing import Callable, List

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.module.board.branch.prune.prune import BranchPrune
from tests.module.board.branch.prune.stand_in_host import StandInHost
from tests.module.lifecycle.tty import TtyProbe


class TestPruneDeletion:
    GONE = ["feature/merged", "feature/T1.01"]
    KEPT = ["main", "develop", "feature/billing", "feature/T9.01"]

    def _backups(self, project: Path) -> List[Path]:
        folder = project / ".git" / "hscaffold" / "backups"
        return sorted(folder.iterdir()) if folder.is_dir() else []

    def test_the_merged_and_the_abandoned_branches_go_and_the_others_stay(
        self,
        project: Path,
        local_names: Callable[[], List[str]],
        origin_names: Callable[[], List[str]],
        git: Callable[..., str],
        prune: Callable[..., ExitCode],
    ) -> None:
        code = prune()

        assert code == ExitCode.SUCCESS
        for name in self.GONE:
            assert name not in local_names()
            assert name not in origin_names()
            assert not git(project, "for-each-ref", f"refs/remotes/origin/{name}")
        for name in self.KEPT:
            assert name in local_names()
            assert name in origin_names()

    def test_the_worktrees_of_the_deleted_branches_go(
        self, project: Path, trees: Path, git: Callable[..., str], prune: Callable[..., ExitCode]
    ) -> None:
        prune()

        assert not (trees / "T1.01").exists()
        assert not (trees / "merged").exists()
        listing = git(project, "worktree", "list")
        assert str(trees) not in listing

    def test_the_bundle_exists_before_the_first_deletion(self, project: Path, prune: Callable[..., ExitCode]) -> None:
        host = StandInHost(GitConfig(host=GitHost.PLAIN), project)

        prune(host=host)

        assert sorted(host.attempts) == sorted(self.GONE)
        assert host.bundle_existed == [True] * len(self.GONE)

    def test_the_restore_command_brings_a_deleted_branch_back_with_its_commits(
        self,
        project: Path,
        probe: TtyProbe,
        local_names: Callable[[], List[str]],
        git: Callable[..., str],
        prune: Callable[..., ExitCode],
    ) -> None:
        tips = {name: git(project, "rev-parse", name) for name in self.GONE}
        prune()

        prefix = BranchPrune.RESTORE.split("{command}")[0]
        lines = [line for line in probe.output.getvalue().splitlines() if prefix in line]
        assert len(lines) == 1
        assert lines[0].startswith(prefix)
        subprocess.run(shlex.split(lines[0][len(prefix) :]), cwd=project, check=True, capture_output=True)

        assert set(self.GONE) <= set(local_names())
        for name in self.GONE:
            assert git(project, "rev-parse", name) == tips[name]
        assert git(project, "log", "-1", "--format=%s", "feature/T1.01") == "T1.01: Own work"

    def test_the_bundle_is_printed_on_its_own_line(
        self, project: Path, probe: TtyProbe, prune: Callable[..., ExitCode]
    ) -> None:
        prune()

        prefix = BranchPrune.BUNDLE.split("{path}")[0]
        lines = [line for line in probe.output.getvalue().splitlines() if line.startswith(prefix)]
        assert len(lines) == 1
        assert Path(lines[0][len(prefix) :]) == self._backups(project)[0]

    def test_the_uncommitted_work_of_a_removed_worktree_is_in_the_bundle(
        self, project: Path, trees: Path, git: Callable[..., str], prune: Callable[..., ExitCode]
    ) -> None:
        worktree = trees / "T1.01"
        (worktree / "README.md").write_text("# Changed\n", encoding="utf-8")
        (worktree / "src" / "app.py").unlink()
        (worktree / "unsaved.txt").write_text("not committed\n", encoding="utf-8")

        prune()

        bundles = self._backups(project)
        assert len(bundles) == 1
        heads = git(project, "bundle", "list-heads", str(bundles[0]))
        assert "refs/hscaffold-backup/" in heads
        assert not worktree.exists()

    def test_nothing_to_delete_prints_nothing_to_delete_and_writes_no_bundle(
        self, project: Path, probe: TtyProbe, prune: Callable[..., ExitCode]
    ) -> None:
        assert prune() == ExitCode.SUCCESS
        bundles = self._backups(project)
        probe.output.truncate(0)
        probe.output.seek(0)

        code = prune()

        assert code == ExitCode.SUCCESS
        assert BranchPrune.NOTHING in probe.output.getvalue()
        assert self._backups(project) == bundles

    def test_a_repository_whose_branches_are_all_deleted_by_hand_has_nothing_to_delete(
        self,
        project: Path,
        trees: Path,
        probe: TtyProbe,
        git: Callable[..., str],
        prune: Callable[..., ExitCode],
    ) -> None:
        for worktree in ("T1.01", "merged"):
            git(project, "worktree", "remove", "--force", str(trees / worktree))
        for name in self.GONE:
            git(project, "push", "-q", "origin", "--delete", name)
            git(project, "branch", "-q", "-D", name)

        code = prune()

        assert code == ExitCode.SUCCESS
        assert BranchPrune.NOTHING in probe.output.getvalue()
        assert self._backups(project) == []
