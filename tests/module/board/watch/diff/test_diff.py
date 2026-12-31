from __future__ import annotations

import asyncio
import logging
import subprocess
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.module.board.watch.diff.diff import PullRequestFiles
from tests.core.git.sample_repository import SampleRepository


class TestPullRequestFiles:
    def _git(self, repository: Path, *arguments: str) -> str:
        result = subprocess.run(["git", *arguments], cwd=repository, check=True, capture_output=True, text=True)
        return result.stdout.strip()

    def _commit(self, repository: Path, name: str) -> str:
        target = repository / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(f"{name}\n", encoding="utf-8")
        self._git(repository, "add", "-A")
        self._git(repository, "commit", "-q", "-m", f"Change {name}")
        return self._git(repository, "rev-parse", "HEAD")

    def _branch(self, folder: Path) -> Path:
        """Give a repository on ``feature``, two commits ahead of ``develop``, which has moved on since."""
        repository = SampleRepository().create(folder)
        self._git(repository, "branch", "-M", "develop")
        self._git(repository, "checkout", "-q", "-b", "feature")
        self._commit(repository, "src/zeta é.py")
        self._commit(repository, "src/app.py")
        self._git(repository, "checkout", "-q", "develop")
        self._commit(repository, "docs/later.md")
        self._git(repository, "checkout", "-q", "feature")
        return repository

    def _changed(self, repository: Path, base: str, head_sha: Optional[str]) -> Optional[List[str]]:
        return asyncio.run(PullRequestFiles(repository).changed(base, head_sha))

    def _state(self, repository: Path) -> List[str]:
        return [
            self._git(repository, "symbolic-ref", "HEAD"),
            self._git(repository, "for-each-ref"),
            self._git(repository, "status", "--porcelain"),
        ]

    def test_the_paths_changed_since_the_branch_left_its_base_are_given_sorted(self, tmp_path: Path) -> None:
        repository = self._branch(tmp_path)
        head = self._git(repository, "rev-parse", "feature")
        assert self._changed(repository, "develop", head) == ["src/app.py", "src/zeta é.py"]

    def test_the_remote_base_is_preferred_to_the_local_one(self, tmp_path: Path) -> None:
        repository = self._branch(tmp_path)
        self._git(repository, "update-ref", "refs/remotes/origin/develop", "feature~1")
        head = self._git(repository, "rev-parse", "feature")
        assert self._changed(repository, "develop", head) == ["src/app.py"]

    def test_reading_the_diff_leaves_the_repository_as_it_was(self, tmp_path: Path) -> None:
        repository = self._branch(tmp_path)
        before = self._state(repository)
        self._changed(repository, "develop", self._git(repository, "rev-parse", "feature"))
        assert self._state(repository) == before

    @pytest.mark.parametrize(
        ("base", "head_sha"),
        [("develop", "0" * 40), ("develop", None), ("absent", "HEAD")],
    )
    def test_a_diff_that_cannot_be_read_gives_nothing_and_warns(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, base: str, head_sha: Optional[str]
    ) -> None:
        repository = self._branch(tmp_path)
        caplog.set_level(logging.DEBUG)
        assert self._changed(repository, base, head_sha) is None
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_a_folder_that_is_no_repository_gives_nothing(self, tmp_path: Path) -> None:
        assert self._changed(tmp_path, "develop", "0" * 40) is None
