from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.engine.managed.file.ignore.ignore import GitIgnoreFile


class TestGitIgnoreFile:
    ENTRIES = [".claude/settings.local.json", ".claude/worktrees/"]

    def test_ensure_creates_the_file_with_the_entries_and_returns_true(self, tmp_path: Path) -> None:
        assert GitIgnoreFile().ensure(tmp_path, self.ENTRIES) is True
        assert (tmp_path / ".gitignore").read_bytes() == b".claude/settings.local.json\n.claude/worktrees/\n"

    def test_the_team_lines_are_kept_in_order_before_the_appended_entries(self, tmp_path: Path) -> None:
        (tmp_path / ".gitignore").write_bytes(b"zeta\nalpha\n")
        GitIgnoreFile().ensure(tmp_path, self.ENTRIES)
        assert (tmp_path / ".gitignore").read_bytes() == (
            b"zeta\nalpha\n.claude/settings.local.json\n.claude/worktrees/\n"
        )

    def test_a_file_without_a_final_newline_gets_one_before_the_entries(self, tmp_path: Path) -> None:
        (tmp_path / ".gitignore").write_bytes(b"build")
        GitIgnoreFile().ensure(tmp_path, [".claude/worktrees/"])
        assert (tmp_path / ".gitignore").read_bytes() == b"build\n.claude/worktrees/\n"

    def test_only_the_missing_entries_are_appended(self, tmp_path: Path) -> None:
        (tmp_path / ".gitignore").write_bytes(b".claude/worktrees/\n")
        assert GitIgnoreFile().ensure(tmp_path, self.ENTRIES) is True
        assert (tmp_path / ".gitignore").read_bytes() == b".claude/worktrees/\n.claude/settings.local.json\n"

    def test_a_second_ensure_returns_false_and_leaves_the_bytes_unchanged(self, tmp_path: Path) -> None:
        GitIgnoreFile().ensure(tmp_path, self.ENTRIES)
        before = (tmp_path / ".gitignore").read_bytes()
        assert GitIgnoreFile().ensure(tmp_path, self.ENTRIES) is False
        assert (tmp_path / ".gitignore").read_bytes() == before

    @pytest.mark.parametrize("line", ["/.claude/worktrees/", "  .claude/worktrees/  "])
    def test_an_entry_listed_with_a_slash_or_spaces_counts_as_listed(self, tmp_path: Path, line: str) -> None:
        (tmp_path / ".gitignore").write_bytes((line + "\n").encode())
        before = (tmp_path / ".gitignore").read_bytes()
        assert GitIgnoreFile().ensure(tmp_path, [".claude/worktrees/"]) is False
        assert (tmp_path / ".gitignore").read_bytes() == before

    @pytest.mark.parametrize(
        ("content", "expected"),
        [
            (b"a\n/.claude/\n", True),
            (b"  .claude/  \n", True),
            (b".claude/\n", True),
            (b"other\n", False),
            (None, False),
        ],
    )
    def test_lists_answers_whether_the_entry_is_listed(
        self, tmp_path: Path, content: Optional[bytes], expected: bool
    ) -> None:
        if content is not None:
            (tmp_path / ".gitignore").write_bytes(content)
        assert GitIgnoreFile().lists(tmp_path, ".claude/") is expected

    def test_lists_never_writes(self, tmp_path: Path) -> None:
        GitIgnoreFile().lists(tmp_path, ".claude/")
        assert not (tmp_path / ".gitignore").exists()

    def test_a_gitignore_that_is_a_folder_is_unreadable(self, tmp_path: Path) -> None:
        (tmp_path / ".gitignore").mkdir()
        with pytest.raises(SETextFileUnreadable):
            GitIgnoreFile().ensure(tmp_path, self.ENTRIES)
