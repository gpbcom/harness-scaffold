"""Each pytest of the checks keeps its files in a folder of its own run, never in the shared one (L-158)."""

from __future__ import annotations

# Standard library imports
import os
import subprocess
import sys
from pathlib import Path
from typing import List

# First-party imports
from bootstrap_harness.checks.kinds.python_packages import PythonPackages
from bootstrap_harness.checks.trees.clean_trees import CleanTrees
from tests.harness.checks.test_checks import MINE, TICKET, two_tickets_at_work


def a_repo(tmp_path: Path) -> Path:
    (tmp_path / "repo").mkdir()
    return two_tickets_at_work(tmp_path / "repo", [MINE, f"docs/tickets/{TICKET}/"])


def base_temp(command: List[str]) -> Path:
    return Path(command[command.index("--basetemp") + 1])


class TestChecksPytestTemp:
    def test_the_checks_of_a_home_give_pytest_a_folder_of_this_run_never_the_shared_one(self, tmp_path: Path) -> None:
        repo = a_repo(tmp_path)
        command = PythonPackages().pytest_command("tests", repo)
        assert "--basetemp" in command
        folder = base_temp(command)
        assert tmp_path in folder.parents
        assert folder.parent == CleanTrees().run_pytest_temp(repo)
        assert folder.parent.parent == CleanTrees().checks_folder(repo)
        assert folder.parent.name == f"erp-checks-{os.getpid()}-repo-pytest"
        assert folder.parent.is_dir()

    def test_the_folder_of_a_run_is_removed_when_its_checks_end(self, tmp_path: Path) -> None:
        repo = a_repo(tmp_path)
        folder = base_temp(PythonPackages().pytest_command("tests", repo))
        folder.mkdir(parents=True)
        (folder / "left.txt").write_text("a test's file", encoding="utf-8")
        CleanTrees().remove_run_pytest_temp(repo)
        assert not folder.parent.exists()

    def test_the_folder_a_killed_run_left_is_swept_and_a_running_one_s_is_kept(self, tmp_path: Path) -> None:
        repo = a_repo(tmp_path)
        checks = CleanTrees().checks_folder(repo)
        gone = subprocess.Popen([sys.executable, "-c", "pass"])
        gone.wait()
        running = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        try:
            left = checks / f"erp-checks-{gone.pid}-T3.11-pytest"
            kept = checks / f"erp-checks-{running.pid}-T6.09-pytest"
            left.mkdir()
            kept.mkdir()
            CleanTrees().sweep_stale_trees(repo)
            assert not left.exists()
            assert kept.is_dir()
        finally:
            running.kill()
            running.wait()
