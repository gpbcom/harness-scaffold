from __future__ import annotations

from pathlib import Path
from typing import Callable, List

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.module.board.branch.exception import SEBranchBackupFailed
from hscaffold.module.board.branch.prune.prune import BranchPrune
from tests.module.board.branch.prune.stand_in_host import StandInHost
from tests.module.lifecycle.tty import TtyProbe


class TestPruneRefusal:
    def _words(self, probe: TtyProbe) -> str:
        return " ".join(probe.output.getvalue().split())

    def test_a_bundle_that_cannot_be_written_stops_everything(
        self,
        project: Path,
        trees: Path,
        local_names: Callable[[], List[str]],
        origin_names: Callable[[], List[str]],
        prune: Callable[..., ExitCode],
    ) -> None:
        git_folder = project / ".git" / "hscaffold"
        git_folder.mkdir(exist_ok=True)
        (git_folder / "backups").write_text("a file, not a folder\n", encoding="utf-8")
        before = (local_names(), origin_names())

        with pytest.raises(SEBranchBackupFailed):
            prune()

        assert (local_names(), origin_names()) == before
        assert (trees / "T1.01").is_dir()
        assert (trees / "merged").is_dir()

    def test_a_host_that_refuses_one_branch_keeps_it_and_its_worktree_and_the_others_go(
        self,
        project: Path,
        trees: Path,
        probe: TtyProbe,
        local_names: Callable[[], List[str]],
        origin_names: Callable[[], List[str]],
        prune: Callable[..., ExitCode],
    ) -> None:
        host = StandInHost(GitConfig(host=GitHost.PLAIN), project, refused=["feature/T1.01"])

        code = prune(host=host)

        assert code == ExitCode.FAILURE
        assert "feature/T1.01" in local_names()
        assert "feature/T1.01" in origin_names()
        assert (trees / "T1.01").is_dir()
        assert "feature/merged" not in local_names()
        assert "feature/merged" not in origin_names()
        assert not (trees / "merged").exists()
        assert BranchPrune.KEPT.split("{cause}")[0].format(branch="feature/T1.01") in self._words(probe)

    def test_force_never_deletes_the_long_lived_branches_and_the_answer_is_a_failure(
        self,
        project: Path,
        probe: TtyProbe,
        local_names: Callable[[], List[str]],
        origin_names: Callable[[], List[str]],
        prune: Callable[..., ExitCode],
    ) -> None:
        code = prune(force=True)

        assert code == ExitCode.FAILURE
        expected = BranchPrune.FORCE_REFUSED.format(main="main", development="develop")
        assert " ".join(expected.split()) in self._words(probe)
        for names in (local_names(), origin_names()):
            for kept in ("main", "develop", "feature/billing", "feature/T9.01"):
                assert kept in names
            assert "feature/merged" not in names
