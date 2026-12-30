from __future__ import annotations

import asyncio
import logging
import subprocess
from pathlib import Path
from typing import List

import pytest

from hscaffold.module.ticket.review.diff.diff import ReviewDiff
from tests.core.git.sample_repository import SampleRepository


class TestReviewDiffSnapshot:
    OWN_FILES = ["src/app.py", "tests/test_app.py"]
    OWN_FOLDERS = ["src/", "tests/"]

    def _git(self, root: Path, *arguments: str) -> str:
        command = ["git", *arguments]
        return subprocess.run(command, cwd=root, check=True, capture_output=True, text=True, encoding="utf-8").stdout

    def _write(self, root: Path, name: str, text: str) -> None:
        (root / name).write_text(text, encoding="utf-8")

    def _tree_files(self, root: Path, tree: str) -> List[str]:
        return self._git(root, "ls-tree", "-r", "--name-only", tree).splitlines()

    def _index_folder_files(self, root: Path) -> List[Path]:
        return sorted(path for path in (root / ".git" / "hscaffold").rglob("*") if path.is_file())

    def test_a_snapshot_is_the_same_tree_id_twice_on_the_same_content(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path)
        self._write(root, "src/app.py", "print('changed')\n")
        diff = ReviewDiff(root)
        first = asyncio.run(diff.snapshot(self.OWN_FILES))
        second = asyncio.run(diff.snapshot(self.OWN_FILES))
        assert first == second
        assert self._git(root, "cat-file", "-t", first).strip() == "tree"
        assert self._git(root, "show", f"{first}:src/app.py") == "print('changed')\n"

    def test_a_snapshot_leaves_the_repository_as_it_was(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path)
        self._write(root, "README.md", "# Staged\n")
        self._git(root, "add", "README.md")
        self._write(root, "src/app.py", "print('changed')\n")
        self._write(root, "src/new.py", "one = 1\n")
        status = self._git(root, "status", "--porcelain")
        cached = self._git(root, "diff", "--cached")
        head = self._git(root, "rev-parse", "HEAD")
        files = self._index_folder_files(root)
        asyncio.run(ReviewDiff(root).snapshot(self.OWN_FOLDERS))
        assert self._git(root, "status", "--porcelain") == status
        assert self._git(root, "diff", "--cached") == cached
        assert self._git(root, "rev-parse", "HEAD") == head
        assert self._index_folder_files(root) == files

    def test_a_new_untracked_own_file_changes_the_tree(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path)
        diff = ReviewDiff(root)
        before = asyncio.run(diff.snapshot(self.OWN_FOLDERS))
        self._write(root, "src/new.py", "one = 1\n")
        after = asyncio.run(diff.snapshot(self.OWN_FOLDERS))
        assert after != before
        assert "src/new.py" in self._tree_files(root, after)

    def test_a_deleted_own_file_changes_the_tree(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path)
        diff = ReviewDiff(root)
        before = asyncio.run(diff.snapshot(self.OWN_FILES))
        (root / "src" / "app.py").unlink()
        after = asyncio.run(diff.snapshot(self.OWN_FILES))
        assert after != before
        assert "src/app.py" not in self._tree_files(root, after)

    def test_a_missing_own_file_that_was_never_tracked_is_no_error(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path)
        diff = ReviewDiff(root)
        expected = asyncio.run(diff.snapshot(self.OWN_FILES))
        assert asyncio.run(diff.snapshot([*self.OWN_FILES, "src/never.py"])) == expected

    def test_the_diff_since_a_tree_shows_only_what_changed_after_it(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path)
        diff = ReviewDiff(root)
        self._write(root, "src/app.py", "print('first')\n")
        tree = asyncio.run(diff.snapshot(self.OWN_FILES))
        self._write(root, "src/app.py", "print('second')\n")
        text = asyncio.run(diff.since(tree, self.OWN_FILES))
        assert "-print('first')" in text
        assert "+print('second')" in text
        assert "print('app')" not in text
        assert "def test_app" not in text

    def test_the_diff_since_a_tree_with_nothing_changed_is_no_change(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path)
        diff = ReviewDiff(root)
        self._write(root, "src/app.py", "print('changed')\n")
        tree = asyncio.run(diff.snapshot(self.OWN_FILES))
        assert asyncio.run(diff.since(tree, self.OWN_FILES)) == ReviewDiff.NO_CHANGE

    def test_the_diff_since_an_unknown_tree_is_the_whole_diff_and_warns(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        root = SampleRepository().create(tmp_path)
        diff = ReviewDiff(root)
        self._write(root, "src/app.py", "print('changed')\n")
        unknown = diff.fingerprint("a diff")
        expected = asyncio.run(diff.text(self.OWN_FILES))
        with caplog.at_level(logging.WARNING):
            text = asyncio.run(diff.since(unknown, self.OWN_FILES))
        assert text == expected
        assert any(record.levelno == logging.WARNING for record in caplog.records)
