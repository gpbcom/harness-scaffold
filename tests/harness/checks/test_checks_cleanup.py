"""The checks clean up after themselves, even after a run that was killed (TKT-27)."""

from __future__ import annotations

# Standard library imports
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Iterator, List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.checks.kinds.python_packages import PythonPackages
from bootstrap_harness.checks.models.exceptions import SECleanTreeError
from bootstrap_harness.checks.trees.clean_trees import CleanTrees
from tests.harness.checks.test_checks import MINE, TICKET, git, two_tickets_at_work


def a_repo(tmp_path: Path) -> Path:
    """Return two tickets at work in a repository of its own folder, beside the temporary folder of the test."""
    (tmp_path / "repo").mkdir()
    return two_tickets_at_work(tmp_path / "repo", [MINE, f"docs/tickets/{TICKET}/"])


def worktrees(repo: Path) -> List[str]:
    listed = subprocess.run(["git", "worktree", "list", "--porcelain"], cwd=repo, capture_output=True, text=True)
    return [line.removeprefix("worktree ") for line in listed.stdout.splitlines() if line.startswith("worktree ")]


def a_left_tree(repo: Path, temp: Path, name: str) -> Path:
    """Make a clean tree in ``temp`` the way a killed run of the checks leaves it: a registered worktree."""
    tree = temp / name
    git(repo, "worktree", "add", "--detach", str(tree), "HEAD")
    return tree


def sweep(repo: Path, temp: Path) -> List[str]:
    return [path.name for path in CleanTrees().sweep_stale_trees(repo, temp)]


def gone_pid() -> int:
    process = subprocess.Popen([sys.executable, "-c", "pass"])
    process.wait()
    return process.pid


@pytest.fixture
def running_pid() -> Iterator[int]:
    process = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    yield process.pid
    process.kill()
    process.wait()


class TestChecksCleanup:
    def test_a_clean_tree_left_by_a_run_that_is_gone_is_removed(self, tmp_path: Path) -> None:
        repo = a_repo(tmp_path)
        temp = tmp_path / "tmp"
        temp.mkdir()
        tree = a_left_tree(repo, temp, f"erp-checks-{gone_pid()}-abc")
        assert sweep(repo, temp) == [tree.name]
        assert not tree.exists()
        assert str(tree) not in worktrees(repo)

    def test_the_clean_tree_of_a_run_still_going_is_kept(self, tmp_path: Path, running_pid: int) -> None:
        repo = a_repo(tmp_path)
        temp = tmp_path / "tmp"
        temp.mkdir()
        tree = a_left_tree(repo, temp, f"erp-checks-{running_pid}-abc")
        assert sweep(repo, temp) == []
        assert tree.is_dir()

    @pytest.mark.parametrize(("age_s", "removed"), [(2 * 3600, True), (60, False)])
    def test_a_tree_named_before_the_process_ids_is_removed_once_an_hour_old(
        self, tmp_path: Path, age_s: int, removed: bool
    ) -> None:
        repo = a_repo(tmp_path)
        temp = tmp_path / "tmp"
        temp.mkdir()
        tree = a_left_tree(repo, temp, "erp-checks-tvssessb")
        then = time.time() - age_s
        os.utime(tree, (then, then))
        assert (sweep(repo, temp) == [tree.name]) is removed
        assert tree.exists() is not removed

    def test_a_tree_that_cannot_be_made_leaves_no_folder_and_no_worktree(self, tmp_path: Path) -> None:
        repo = tmp_path / "empty"
        repo.mkdir()
        git(repo, "init", "-q")
        temp = tmp_path / "tmp"
        temp.mkdir()
        with pytest.raises(SECleanTreeError, match="Could not make the clean worktree"):
            CleanTrees().isolated_tree([], repo, temp)
        assert list(temp.iterdir()) == []
        assert worktrees(repo) == [str(repo)]

    def test_a_clean_tree_goes_with_the_temporary_files_of_pytest_beside_it(self, tmp_path: Path) -> None:
        repo = a_repo(tmp_path)
        temp = tmp_path / "tmp"
        temp.mkdir()
        trees = CleanTrees()
        tree = trees.isolated_tree(CheckRepository().changed_files("develop", TICKET, repo), repo, temp)
        side = trees.pytest_temp(tree)
        side.mkdir()
        (side / "f").write_text("x", encoding="utf-8")
        trees.remove_tree(tree, repo)
        assert re.fullmatch(r"erp-checks-\d+-\w+", tree.name)
        assert not tree.exists()
        assert not side.exists()
        assert list(temp.iterdir()) == []

    def test_pytest_keeps_its_temporary_files_beside_the_clean_tree(self, tmp_path: Path) -> None:
        tree = tmp_path / "erp-checks-123-abc"
        command = PythonPackages().pytest_command("backend/models/tests", tree)
        assert command[command.index("--basetemp") + 1] == str(
            tmp_path / "erp-checks-123-abc-pytest" / "backend-models-tests"
        )
        # A checkout that is no clean tree gets a folder of this run, never the /tmp/pytest-of-<user> every pytest
        # shares (L-158). The repository's root is no example: the checks run these very tests inside a clean tree.
        checkout = tmp_path / "checkout"
        command = PythonPackages().pytest_command("tests", checkout)
        assert command[command.index("--basetemp") + 1] == str(CleanTrees().run_pytest_temp(checkout) / "tests")
        assert not checkout.exists()

    def test_pytest_runs_with_the_temporary_folder_it_is_given_beside_the_clean_tree(self, tmp_path: Path) -> None:
        tree = tmp_path / "erp-checks-123-abc"
        (tree / "tests").mkdir(parents=True)
        (tree / "tests" / "test_one.py").write_text(
            "def test_one(tmp_path):\n    assert tmp_path.is_dir()\n", encoding="utf-8"
        )
        command = PythonPackages().pytest_command("tests", tree)
        basetemp = command[command.index("--basetemp") + 1]
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "tests", "-q", "-p", "no:cacheprovider", "--basetemp", basetemp],
            cwd=tree,
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stdout + result.stderr
