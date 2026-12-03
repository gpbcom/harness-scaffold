"""A moved file is listed at its old and its new path, so the clean tree never keeps it at its old place (TKT-6)."""

from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path
from typing import List

# First-party imports
from bootstrap_harness.checks.trees.clean_trees import CleanTrees
from tests.harness.checks.test_checks import TICKET, changed, git, two_tickets_at_work

OLD = "backend/services/mine/src/erp_mine/moved.py"
NEW = "backend/mine/src/erp_mine/moved.py"
BODY = "".join(f"line {number} of a file git sees as the same file\n" for number in range(40))


def repository_with_a_moved_file(tmp_path: Path) -> Path:
    """Return a repository whose committed file ``OLD`` is moved with ``git mv``, uncommitted, to ``NEW``."""
    repo = two_tickets_at_work(tmp_path, ["backend/services/", "backend/mine/", f"docs/tickets/{TICKET}/"])
    (repo / OLD).parent.mkdir(parents=True, exist_ok=True)
    (repo / OLD).write_text(BODY, encoding="utf-8")
    git(repo, "add", "-f", OLD)
    git(repo, "commit", "-m", "a file to move")
    (repo / NEW).parent.mkdir(parents=True, exist_ok=True)
    git(repo, "mv", OLD, NEW)
    return repo


def tree_files(repo: Path, tree: str) -> List[str]:
    """Return the paths of a git tree."""
    out = subprocess.run(["git", "ls-tree", "-r", "--name-only", tree], cwd=repo, check=True, capture_output=True)
    return out.stdout.decode("utf-8").splitlines()


class TestChecksMovedFiles:
    def test_a_moved_file_is_listed_at_its_old_and_its_new_path(self, tmp_path: Path) -> None:
        files = changed(repository_with_a_moved_file(tmp_path))
        assert OLD in files
        assert NEW in files

    def test_the_clean_tree_does_not_keep_a_moved_file_at_its_old_path(self, tmp_path: Path) -> None:
        repo = repository_with_a_moved_file(tmp_path)
        files = tree_files(repo, CleanTrees().changes_tree(changed(repo), repo))
        assert NEW in files
        assert OLD not in files
