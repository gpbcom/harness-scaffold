from __future__ import annotations

# Standard library imports
import os
import subprocess
from pathlib import Path

# First-party imports
from bootstrap_harness.reports.gantt.roadmap.git_history import GitHistory

GIT_ENV = {
    "GIT_AUTHOR_NAME": "T",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "T",
    "GIT_COMMITTER_EMAIL": "t@example.com",
}


def git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, env={**os.environ, **GIT_ENV})


def develop_ref(repo: Path) -> str:
    return GitHistory().develop_ref(repo)


class TestDevelopRef:
    def test_a_repository_without_a_remote_reads_its_local_develop(self, tmp_path: Path) -> None:
        git(tmp_path, "init", "-b", "develop")
        git(tmp_path, "commit", "--allow-empty", "-m", "one")
        assert develop_ref(tmp_path) == "develop"

    def test_a_checkout_without_develop_uses_origin_develop(self, tmp_path: Path) -> None:
        origin = tmp_path / "origin"
        origin.mkdir()
        git(origin, "init", "-b", "develop")
        git(origin, "commit", "--allow-empty", "-m", "one")
        git(tmp_path, "clone", "--quiet", str(origin), "clone")
        clone = tmp_path / "clone"
        git(clone, "checkout", "--quiet", "--detach")
        git(clone, "branch", "-D", "develop")
        assert develop_ref(clone) == "origin/develop"

    def test_a_stale_local_develop_gives_way_to_origin_develop(self, tmp_path: Path) -> None:
        origin = tmp_path / "origin"
        origin.mkdir()
        git(origin, "init", "-b", "develop")
        git(origin, "commit", "--allow-empty", "-m", "one")
        git(tmp_path, "clone", "--quiet", str(origin), "clone")
        clone = tmp_path / "clone"
        git(origin, "commit", "--allow-empty", "-m", "two")
        git(clone, "fetch", "--quiet", "origin")
        assert develop_ref(clone) == "origin/develop"

    def test_a_ci_checkout_of_a_pull_request_uses_its_own_commit(self, tmp_path: Path) -> None:
        git(tmp_path, "init", "-b", "pull-request")
        git(tmp_path, "commit", "--allow-empty", "-m", "one")
        assert develop_ref(tmp_path) == "HEAD"
