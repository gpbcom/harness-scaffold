"""The files a ticket changed are measured from ``origin/develop``, never from a stale local ``develop`` (TKT-24)."""

from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from bootstrap_harness.checks.check_repository import CheckRepository
from tests.harness.checks.test_checks import git

LATE = "backend/late/src/erp_late/added_after.py"


def repository_with_a_stale_develop(tmp_path: Path) -> Path:
    """Return a clone whose local ``develop`` lags behind ``origin/develop``, with ``LATE`` deleted, uncommitted."""
    origin = tmp_path / "origin.git"
    git(tmp_path, "init", "--bare", "-b", "develop", str(origin))
    seed = tmp_path / "seed"
    git(tmp_path, "clone", str(origin), str(seed))
    (seed / "base.txt").write_text("base\n", encoding="utf-8")
    git(seed, "add", "-A")
    git(seed, "commit", "-m", "base")
    git(seed, "push", "origin", "HEAD:develop")
    work = tmp_path / "work"
    git(tmp_path, "clone", str(origin), str(work))
    (seed / LATE).parent.mkdir(parents=True)
    (seed / LATE).write_text("x = 1\n", encoding="utf-8")
    git(seed, "add", "-A")
    git(seed, "commit", "-m", "added after the local develop")
    git(seed, "push", "origin", "HEAD:develop")
    git(work, "fetch", "origin")
    git(work, "checkout", "-b", "feature/tickets", "origin/develop")
    (work / LATE).unlink()
    return work


def a_repository_with_a_deleted_file(tmp_path: Path, branch: str) -> Path:
    """Return a repository without a remote, on ``branch``, whose only file is deleted, uncommitted."""
    git(tmp_path, "init", "-b", branch)
    (tmp_path / "a.txt").write_text("a\n", encoding="utf-8")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-m", "a")
    (tmp_path / "a.txt").unlink()
    return tmp_path


class TestChecksOriginDevelop:
    def test_a_file_added_to_origin_develop_and_deleted_by_the_ticket_is_listed(self, tmp_path: Path) -> None:
        work = repository_with_a_stale_develop(tmp_path)
        assert LATE in CheckRepository().changed_files("develop", "", work)

    def test_without_a_remote_the_local_develop_is_the_base(self, tmp_path: Path) -> None:
        repo = a_repository_with_a_deleted_file(tmp_path, "develop")
        assert CheckRepository().changed_files("develop", "", repo) == ["a.txt"]

    def test_without_any_develop_the_changes_are_measured_from_head(self, tmp_path: Path) -> None:
        repo = a_repository_with_a_deleted_file(tmp_path, "main")
        assert CheckRepository().changed_files("develop", "", repo) == ["a.txt"]
