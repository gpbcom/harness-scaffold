"""The backup of ``tickets.py prune`` runs no Git LFS filter in the worktrees it saves (TKT-25).

Before it removes a worker's worktree, prune saves its uncommitted work: a commit of every file of the worktree on a
temporary index. With the repository's LFS filter on, that hashed every LFS pointer of the checkout through
``git-lfs`` (17 s a worktree for SimpleERP's 90 000 files, against 1.6 s without), so the prune of P0's 60 workers
was killed by its timeout before it deleted anything. Here the LFS filter logs the folder it runs in, and fails outside
the main checkout. Each test reads no global or system git configuration, where an installed Git LFS sets its own.
"""

from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from tests.harness.tickets.helpers import DONE, branch_with_commit, git, make_repo, run

POINTER = "version https://git-lfs.github.com/spec/v1\noid sha256:{}\nsize 1\n"
IMAGE = "docs/image.png"
WORKER = "worktree-wf_old-1"
FILTER_LOG = "lfs-filter.log"
NO_LFS = [
    "-c",
    "filter.lfs.smudge=",
    "-c",
    "filter.lfs.clean=",
    "-c",
    "filter.lfs.process=",
    "-c",
    "filter.lfs.required=false",
]


class TestPruneLfs:
    @pytest.fixture(autouse=True)
    def no_global_git_configuration(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        configuration = tmp_path / "gitconfig"
        configuration.write_text("[user]\n\tname = Tests\n\temail = tests@example.invalid\n", encoding="utf-8")
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(configuration))
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")

    def repository_with_a_saved_worker(self, tmp_path: Path) -> Path:
        main = make_repo(tmp_path)
        (main / IMAGE).parent.mkdir(parents=True, exist_ok=True)
        (main / IMAGE).write_text(POINTER.format("0" * 64), encoding="utf-8")
        (main / ".gitattributes").write_text("*.png filter=lfs diff=lfs merge=lfs -text\n", encoding="utf-8")
        git(main, *NO_LFS, "add", IMAGE, ".gitattributes")
        git(main, *NO_LFS, "commit", "-q", "-m", "an image stored in LFS")
        branch_with_commit(main, WORKER, "task.py", "first attempt\n", f"{DONE} K01: first attempt")
        worktree = main.parent / "worktrees" / WORKER
        git(main, *NO_LFS, "worktree", "add", "-q", str(worktree), WORKER)
        (worktree / "left.txt").write_text("uncommitted\n", encoding="utf-8")
        log = tmp_path / FILTER_LOG
        command = f"""sh -c 'pwd >> "{log}"; [ "$(pwd)" = "{main.resolve()}" ] || exit 1; cat'"""
        git(main, "config", "filter.lfs.smudge", command)
        git(main, "config", "filter.lfs.clean", command)
        git(main, "config", "filter.lfs.required", "true")
        return main

    def filter_runs(self, main: Path) -> List[str]:
        log = main.parent / FILTER_LOG
        return log.read_text(encoding="utf-8").splitlines() if log.is_file() else []

    def test_the_backup_of_a_worktree_runs_no_lfs_filter(self, tmp_path: Path) -> None:
        main = self.repository_with_a_saved_worker(tmp_path)
        worktree = main.parent / "worktrees" / WORKER
        result = run(main, "prune")
        assert result.returncode == 0, result.stderr
        assert not worktree.exists()
        assert not [folder for folder in self.filter_runs(main) if folder != str(main.resolve())]

    def test_the_backup_keeps_the_pointer_and_the_uncommitted_work(self, tmp_path: Path) -> None:
        main = self.repository_with_a_saved_worker(tmp_path)
        assert run(main, "prune").returncode == 0
        [bundle] = sorted((main / ".git" / "erp" / "backups").glob("*.bundle"))
        heads = git(main, "bundle", "list-heads", str(bundle))
        [saved] = [line.split()[1] for line in heads.splitlines() if "refs/erp-backup/" in line]
        git(main, "fetch", "-q", str(bundle), f"{saved}:refs/restored/worker")
        assert git(main, "show", "refs/restored/worker:left.txt") == "uncommitted"
        assert git(main, *NO_LFS, "show", f"refs/restored/worker:{IMAGE}") == POINTER.format("0" * 64).strip()
