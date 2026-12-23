from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.ticket.finish.selection.selection import FinishSelection
from tests.core.git.sample_repository import SampleRepository


class TestFinishSelection:
    def _git(self, root: Path, *arguments: str) -> None:
        subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True)

    def _repository(self, tmp_path: Path) -> Path:
        root = SampleRepository().create(tmp_path)
        (root / ".gitignore").write_text("ignored.log\n", encoding="utf-8")
        self._git(root, "add", ".gitignore")
        self._git(root, "commit", "-q", "-m", "Ignore the logs")
        return root

    def _changed(self, root: Path) -> List[str]:
        return asyncio.run(FinishSelection(root).changed())

    def test_a_clean_repository_has_no_changed_file(self, tmp_path: Path) -> None:
        assert self._changed(self._repository(tmp_path)) == []

    def test_modified_staged_deleted_and_untracked_files_are_listed_sorted(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        (root / "README.md").write_text("# Changed\n", encoding="utf-8")
        (root / "src" / "app.py").write_text("print('staged')\n", encoding="utf-8")
        self._git(root, "add", "src/app.py")
        (root / "tests" / "test_app.py").unlink()
        (root / "docs" / "tickets" / "T1.01").mkdir(parents=True)
        (root / "docs" / "tickets" / "T1.01" / "TICKET.md").write_text("# T1.01: A\n", encoding="utf-8")
        (root / "new.txt").write_text("new\n", encoding="utf-8")
        assert self._changed(root) == [
            "README.md",
            "docs/tickets/T1.01/TICKET.md",
            "new.txt",
            "src/app.py",
            "tests/test_app.py",
        ]

    def test_an_ignored_file_is_left_out(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        (root / "ignored.log").write_text("noise\n", encoding="utf-8")
        assert self._changed(root) == []

    def test_a_file_equal_to_head_is_left_out(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        (root / "README.md").write_text("# Changed\n", encoding="utf-8")
        (root / "README.md").write_text("# Sample\n", encoding="utf-8")
        assert self._changed(root) == []

    def test_a_rename_gives_both_paths(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._git(root, "mv", "README.md", "GUIDE.md")
        assert self._changed(root) == ["GUIDE.md", "README.md"]

    @pytest.mark.parametrize(
        ("changed", "own_files", "own", "foreign"),
        [
            (["a.md", "b.md"], ["a.md"], ["a.md"], ["b.md"]),
            (
                ["docs/tickets/T1.01/PLAN.md", "docs/tickets/T1.01/sub/x.md", "src/x.py"],
                ["docs/tickets/T1.01/"],
                ["docs/tickets/T1.01/PLAN.md", "docs/tickets/T1.01/sub/x.md"],
                ["src/x.py"],
            ),
            (["docs/tickets/T1.011/x.md"], ["docs/tickets/T1.01/"], [], ["docs/tickets/T1.011/x.md"]),
            (["docs/tickets/T1.01"], ["docs/tickets/T1.01/"], [], ["docs/tickets/T1.01"]),
            (["b.md", "a.md", "b.md", "c.md", "c.md"], ["b.md", "c.md"], ["b.md", "c.md"], ["a.md"]),
        ],
    )
    def test_split_separates_own_files_from_foreign_ones(
        self, tmp_path: Path, changed: List[str], own_files: List[str], own: List[str], foreign: List[str]
    ) -> None:
        assert FinishSelection(tmp_path).split(changed, own_files) == (own, foreign)
