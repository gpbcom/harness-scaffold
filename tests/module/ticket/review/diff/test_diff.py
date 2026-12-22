from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path

from hscaffold.module.ticket.review.diff.diff import ReviewDiff
from tests.core.git.sample_repository import SampleRepository


def git(root: Path, *arguments: str) -> str:
    return subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True, text=True).stdout


def a_root(tmp_path: Path) -> Path:
    return SampleRepository().create(tmp_path)


class TestReviewDiff:
    def test_a_changed_tracked_own_file_shows_its_change(self, tmp_path: Path) -> None:
        root = a_root(tmp_path)
        (root / "src" / "app.py").write_text("print('changed')\n", encoding="utf-8")
        text = asyncio.run(ReviewDiff(root).text(["src/app.py"]))
        assert "-print('app')" in text
        assert "+print('changed')" in text

    def test_a_new_untracked_own_file_shows_in_full(self, tmp_path: Path) -> None:
        root = a_root(tmp_path)
        (root / "src" / "new.py").write_text("one = 1\ntwo = 2\n", encoding="utf-8")
        text = asyncio.run(ReviewDiff(root).text(["src/"]))
        assert "src/new.py" in text
        assert "+one = 1" in text
        assert "+two = 2" in text

    def test_a_changed_file_that_is_not_an_own_file_is_left_out(self, tmp_path: Path) -> None:
        root = a_root(tmp_path)
        (root / "README.md").write_text("# Changed\n", encoding="utf-8")
        (root / "src" / "app.py").write_text("print('changed')\n", encoding="utf-8")
        text = asyncio.run(ReviewDiff(root).text(["src/app.py"]))
        assert "README.md" not in text
        assert "+print('changed')" in text

    def test_nothing_changed_gives_no_change(self, tmp_path: Path) -> None:
        root = a_root(tmp_path)
        assert asyncio.run(ReviewDiff(root).text(["src/", "tests/"])) == ReviewDiff.NO_CHANGE

    def test_only_a_foreign_change_gives_no_change(self, tmp_path: Path) -> None:
        root = a_root(tmp_path)
        (root / "README.md").write_text("# Changed\n", encoding="utf-8")
        assert asyncio.run(ReviewDiff(root).text(["src/"])) == ReviewDiff.NO_CHANGE

    def test_it_stages_and_commits_nothing(self, tmp_path: Path) -> None:
        root = a_root(tmp_path)
        (root / "src" / "app.py").write_text("print('changed')\n", encoding="utf-8")
        (root / "src" / "new.py").write_text("one = 1\n", encoding="utf-8")
        head = git(root, "rev-parse", "HEAD")
        index = git(root, "ls-files", "-s")
        status = git(root, "status", "--porcelain")
        asyncio.run(ReviewDiff(root).text(["src/"]))
        assert git(root, "rev-parse", "HEAD") == head
        assert git(root, "ls-files", "-s") == index
        assert git(root, "status", "--porcelain") == status

    def test_the_fingerprint_is_the_same_for_the_same_text(self, tmp_path: Path) -> None:
        diff = ReviewDiff(tmp_path)
        assert diff.fingerprint("a diff") == diff.fingerprint("a diff")
        assert len(diff.fingerprint("a diff")) == 64

    def test_the_fingerprint_differs_for_another_text(self, tmp_path: Path) -> None:
        diff = ReviewDiff(tmp_path)
        assert diff.fingerprint("a diff") != diff.fingerprint("another diff")
