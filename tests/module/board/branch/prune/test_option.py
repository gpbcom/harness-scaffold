from __future__ import annotations

from pathlib import Path
from typing import Callable, List

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.branch.prune.prune import BranchPrune
from tests.module.lifecycle.tty import TtyProbe


class TestPruneOption:
    def _words(self, probe: TtyProbe) -> str:
        return " ".join(probe.output.getvalue().split())

    def test_a_dry_run_deletes_nothing_and_writes_no_bundle_and_names_the_branches(
        self,
        project: Path,
        trees: Path,
        probe: TtyProbe,
        local_names: Callable[[], List[str]],
        origin_names: Callable[[], List[str]],
        prune: Callable[..., ExitCode],
    ) -> None:
        before = (local_names(), origin_names())

        code = prune(dry_run=True)

        assert code == ExitCode.SUCCESS
        assert (local_names(), origin_names()) == before
        assert (trees / "T1.01").is_dir()
        assert (trees / "merged").is_dir()
        assert not (project / ".git" / "hscaffold" / "backups").exists()
        words = self._words(probe)
        assert BranchPrune.DRY_RUN in words
        for name in ("feature/merged", "feature/T1.01"):
            assert BranchPrune.WOULD_DELETE.split("(")[0].format(branch=name) in words

    def test_rebase_live_rebases_the_live_branches_after_the_deletions(
        self, project: Path, git: Callable[..., str], prune: Callable[..., ExitCode]
    ) -> None:
        open_tip = git(project, "rev-parse", "feature/T9.01")
        develop_tip = git(project, "rev-parse", "develop")

        code = prune(rebase_live=True)

        assert code == ExitCode.SUCCESS
        assert git(project, "merge-base", "--is-ancestor", "develop", "feature/billing") == ""
        assert git(project, "log", "-1", "--format=%s", "feature/billing") == "Add billing"
        assert git(project, "rev-parse", "feature/T9.01") == open_tip
        assert git(project, "rev-parse", "develop") == develop_tip

    def test_a_dry_run_with_rebase_live_only_names_the_live_branches(
        self, project: Path, probe: TtyProbe, git: Callable[..., str], prune: Callable[..., ExitCode]
    ) -> None:
        billing_tip = git(project, "rev-parse", "feature/billing")

        code = prune(dry_run=True, rebase_live=True)

        assert code == ExitCode.SUCCESS
        assert git(project, "rev-parse", "feature/billing") == billing_tip
        assert BranchPrune.WOULD_REBASE.split("{base}")[0].format(branch="feature/billing") in self._words(probe)
