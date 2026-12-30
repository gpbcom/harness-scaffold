"""A worker's temporary folder sits beside the main checkout and goes with its worktree (TKT-27, L-205).

On 2026-12-30 one live pytest a worker had started in its worktree held 407,750 files in
``/tmp/pytest-of-<user>/pytest-7956``, and ``/tmp``, a tmpfs of 1,048,576 inodes, ran out of them.
"""

from __future__ import annotations

# Standard library imports
import json
import shutil
import subprocess
import sys
from pathlib import Path

# First-party imports
from bootstrap_harness.checks.trees.clean_trees import CleanTrees
from bootstrap_harness.checks.trees.worker_temps import WorkerTemps
from bootstrap_harness.tickets.tree.work.ticket_integrator import TicketIntegrator
from tests.harness.checks.test_checks import MINE, TICKET, git, two_tickets_at_work

REPOSITORY = Path(__file__).resolve().parents[3]


def a_worktree(main: Path, name: str) -> Path:
    """Make the folder of a worker worktree, as Claude Code places it: ``<main>/.claude/worktrees/<name>``."""
    tree = main / ".claude" / "worktrees" / name
    tree.mkdir(parents=True)
    return tree


def filled(folder: Path) -> Path:
    """Put pytest's files in a worker's temporary folder, as a run of its own leaves them."""
    run = folder / "pytest-of-someone" / "pytest-7956" / "popen-gw0" / "test_one0"
    run.mkdir(parents=True)
    (run / "file.txt").write_text("a test's file", encoding="utf-8")
    return folder


class TestWorkerTemps:
    def test_a_worker_s_folder_is_beside_the_main_checkout_never_in_tmp_nor_in_git(self, tmp_path: Path) -> None:
        main = tmp_path / "repo"
        tree = a_worktree(main, "wf_abc-1")
        folder = CleanTrees().worker_temp(tree)
        assert folder == tmp_path / ".repo-erp-checks" / "worker-wf_abc-1-tmp"
        assert folder.is_dir()
        assert not folder.is_relative_to(main)
        assert ".git" not in folder.parts

    def test_the_worker_worktree_is_read_from_any_folder_inside_it(self, tmp_path: Path) -> None:
        main = tmp_path / "repo"
        tree = a_worktree(main, "wf_abc-1")
        (tree / "tests" / "harness").mkdir(parents=True)
        workers = WorkerTemps()
        assert workers.worktree_of(tree) == tree
        assert workers.worktree_of(tree / "tests" / "harness") == tree
        assert workers.worktree_of(main) is None
        assert workers.worktree_of(main / ".claude" / "worktrees") is None
        assert workers.worktree_of(tmp_path / "elsewhere") is None

    def test_the_sweep_removes_the_folder_of_a_gone_worktree_and_keeps_a_live_one(self, tmp_path: Path) -> None:
        main = tmp_path / "repo"
        live = a_worktree(main, "wf_abc-1")
        gone = a_worktree(main, "wf_abc-2")
        trees = CleanTrees()
        kept = filled(trees.worker_temp(live))
        left = filled(trees.worker_temp(gone))
        shutil.rmtree(gone)
        assert trees.sweep_worker_temps(main) == [left]
        assert not left.exists()
        assert (kept / "pytest-of-someone" / "pytest-7956" / "popen-gw0" / "test_one0" / "file.txt").is_file()

    def test_the_sweep_touches_nothing_but_the_workers_folders(self, tmp_path: Path) -> None:
        main = tmp_path / "repo"
        main.mkdir()
        checks = tmp_path / ".repo-erp-checks"
        (checks / "erp-checks-1-tree").mkdir(parents=True)
        (checks / "my-notes").mkdir()
        (checks / "worker-wf_abc-9-tmp.txt").write_text("not a folder", encoding="utf-8")
        assert CleanTrees().sweep_worker_temps(main) == []
        assert (checks / "erp-checks-1-tree").is_dir()
        assert (checks / "my-notes").is_dir()
        assert (checks / "worker-wf_abc-9-tmp.txt").is_file()

    def test_the_sweep_never_fails_a_run(self, tmp_path: Path) -> None:
        assert WorkerTemps().sweep(tmp_path / "absent", tmp_path / "repo") == []
        (tmp_path / "a-file").write_text("not a folder", encoding="utf-8")
        assert WorkerTemps().sweep(tmp_path / "a-file", tmp_path / "repo") == []

    def test_the_next_run_of_checks_sweeps_a_gone_worker_s_folder(self, tmp_path: Path) -> None:
        (tmp_path / "repo").mkdir()
        repo = two_tickets_at_work(tmp_path / "repo", [MINE, f"docs/tickets/{TICKET}/"])
        trees = CleanTrees()
        gone = a_worktree(repo, "wf_abc-2")
        left = filled(trees.worker_temp(gone))
        shutil.rmtree(gone)
        trees.sweep_stale_trees(repo)
        assert not left.exists()

    def test_the_subagent_stop_hook_sweeps_a_gone_worker_s_folder(self, tmp_path: Path) -> None:
        main = tmp_path / "repo"
        live = a_worktree(main, "wf_abc-1")
        gone = a_worktree(main, "wf_abc-2")
        trees = CleanTrees()
        kept = trees.worker_temp(live)
        left = filled(trees.worker_temp(gone))
        shutil.rmtree(gone)
        result = subprocess.run(
            [sys.executable, str(REPOSITORY / ".claude" / "hooks" / "check_touched.py")],
            input=json.dumps({"cwd": str(live)}),
            capture_output=True,
            text=True,
            timeout=120,
        )
        assert result.returncode == 0, result.stderr
        assert not left.exists()
        assert kept.is_dir()

    def test_integrating_a_worker_removes_its_folder_with_its_worktree(self, tmp_path: Path) -> None:
        (tmp_path / "repo").mkdir()
        repo = two_tickets_at_work(tmp_path / "repo", [MINE, f"docs/tickets/{TICKET}/"])
        tree = repo / ".claude" / "worktrees" / "wf_abc-3"
        git(repo, "worktree", "add", "--detach", str(tree), "HEAD")
        folder = filled(CleanTrees().worker_temp(tree))
        TicketIntegrator([]).remove_worktree(repo, {"worktree": str(tree)})
        assert not tree.exists()
        assert not folder.exists()
