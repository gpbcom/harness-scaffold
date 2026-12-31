from __future__ import annotations

import json
import logging
import os
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest

from hscaffold.model.extension.adapter.git.enums import CheckState, ReviewState
from hscaffold.model.module.board.watch.comment.comment import WatchedComment
from hscaffold.model.module.board.watch.enums import CommentOutcome, CommentVerdict, MergeStatus, RoundGate
from hscaffold.model.module.board.watch.round.round import FixRound
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.watch.exception import SEWatchFileUnreadable, SEWatchFileUnwritable
from hscaffold.module.board.watch.store.store import PullRequestWatchFile
from tests.core.git.sample_repository import SampleRepository

SENTINELS = [
    "https://example.invalid/sentinel-url/pull/42",
    "Sentinel title text",
    "sentinel-head-branch",
    "sentinel-base-branch",
    "abcdef1234567",
    "sentinel-failed-check",
    "sentinel-comment-id",
    "sentinel-author",
    "sentinel/inline/path.py",
    "b51e" * 16,
    "sentinel reason text",
    "sentinel round reason",
    "sentinel-qa-run",
    "0c7d2e9aaaa",
]


def a_watch(number: int = 42) -> PullRequestWatch:
    comment = WatchedComment.model_validate(
        {
            "id": "sentinel-comment-id",
            "author": "sentinel-author",
            "allowed": True,
            "path": "sentinel/inline/path.py",
            "line": 12,
            "body-sha": "b51e" * 16,
            "verdict": CommentVerdict.SIMPLE,
            "reason": "sentinel reason text",
            "outcome": CommentOutcome.FIXED,
            "fix-sha": "0c7d2e9aaaa",
        }
    )
    fix_round = FixRound.model_validate(
        {
            "id": "T6.03-r2",
            "comments": ["sentinel-comment-id"],
            "gate": RoundGate.STOPPED,
            "reason": "sentinel round reason",
            "qa-run": "sentinel-qa-run",
        }
    )
    return PullRequestWatch.model_validate(
        {
            "number": number,
            "url": "https://example.invalid/sentinel-url/pull/42",
            "title": "Sentinel title text",
            "ticket": "T6.03",
            "head": "sentinel-head-branch",
            "base": "sentinel-base-branch",
            "head-sha": "abcdef1234567",
            "draft": False,
            "automerge": True,
            "checks": CheckState.FAILURE,
            "failed-checks": ["sentinel-failed-check"],
            "review": ReviewState.CHANGES_REQUESTED,
            "merge": MergeStatus.WAITS_FOR_CHECKS,
            "comments": [comment],
            "round": fix_round,
            "read-at": datetime(2026, 12, 29, 9, 0, 12, tzinfo=UTC),
        }
    )


def git(folder: Path, *arguments: str) -> str:
    completed = subprocess.run(["git", *arguments], cwd=folder, check=True, capture_output=True, text=True)
    return completed.stdout


def a_worktree(tmp_path: Path) -> Path:
    repository = SampleRepository().create(tmp_path)
    worktree = tmp_path / "linked wörktree"
    git(repository, "worktree", "add", "-q", "-b", "linked", str(worktree))
    return worktree


class TestPullRequestWatchFile:
    def test_the_folder_is_under_the_git_folder_of_a_clone(self, tmp_path: Path) -> None:
        repository = SampleRepository().create(tmp_path)
        assert PullRequestWatchFile(repository).folder() == repository / ".git" / "hscaffold" / "watch"

    def test_the_folder_follows_the_gitdir_line_of_a_worktree(self, tmp_path: Path) -> None:
        worktree = a_worktree(tmp_path)
        git_dir = Path(git(worktree, "rev-parse", "--absolute-git-dir").strip())
        assert (worktree / ".git").is_file()
        assert PullRequestWatchFile(worktree).folder().resolve() == (git_dir / "hscaffold" / "watch").resolve()

    def test_a_relative_gitdir_line_is_resolved_against_the_root(self, tmp_path: Path) -> None:
        (tmp_path / "elsewhere").mkdir()
        (tmp_path / ".git").write_text("gitdir: elsewhere\n", encoding="utf-8")
        expected = tmp_path / "elsewhere" / "hscaffold" / "watch"
        assert PullRequestWatchFile(tmp_path).folder().resolve() == expected.resolve()

    def test_the_path_is_the_number_with_the_json_suffix(self, tmp_path: Path) -> None:
        store = PullRequestWatchFile(SampleRepository().create(tmp_path))
        assert store.path(42) == store.folder() / "42.json"

    def test_a_write_then_a_read_give_back_an_equal_watch(self, tmp_path: Path) -> None:
        store = PullRequestWatchFile(SampleRepository().create(tmp_path))
        store.write(a_watch())
        assert store.read(42) == a_watch()

    def test_the_file_is_sorted_kebab_case_utf_8_with_lf_line_ends(self, tmp_path: Path) -> None:
        store = PullRequestWatchFile(SampleRepository().create(tmp_path))
        store.write(a_watch())
        data = store.path(42).read_bytes()
        assert b"\r" not in data
        assert data.endswith(b"}\n")
        document = json.loads(data.decode("utf-8"))
        assert list(document) == sorted(document)
        assert {"head-sha", "failed-checks", "read-at"} <= set(document)
        assert data.decode("utf-8").startswith('{\n  "')

    def test_two_writes_of_one_watch_give_the_same_bytes(self, tmp_path: Path) -> None:
        store = PullRequestWatchFile(SampleRepository().create(tmp_path))
        store.write(a_watch())
        first = store.path(42).read_bytes()
        store.write(a_watch())
        assert store.path(42).read_bytes() == first

    def test_a_write_leaves_no_temporary_file(self, tmp_path: Path) -> None:
        store = PullRequestWatchFile(SampleRepository().create(tmp_path))
        store.write(a_watch())
        store.write(a_watch())
        assert [entry.name for entry in store.folder().iterdir()] == ["42.json"]

    def test_a_write_leaves_the_working_tree_clean(self, tmp_path: Path) -> None:
        repository = SampleRepository().create(tmp_path)
        PullRequestWatchFile(repository).write(a_watch())
        assert git(repository, "status", "--porcelain") == ""

    def test_a_write_in_a_worktree_leaves_it_clean(self, tmp_path: Path) -> None:
        worktree = a_worktree(tmp_path)
        store = PullRequestWatchFile(worktree)
        store.write(a_watch())
        assert store.read(42) == a_watch()
        assert git(worktree, "status", "--porcelain") == ""

    def test_the_numbers_of_an_absent_folder_are_none_at_all(self, tmp_path: Path) -> None:
        assert PullRequestWatchFile(SampleRepository().create(tmp_path)).numbers() == []

    def test_the_numbers_are_those_of_the_number_json_files_sorted(self, tmp_path: Path) -> None:
        store = PullRequestWatchFile(SampleRepository().create(tmp_path))
        store.folder().mkdir(parents=True)
        for name in ["10.json", "9.json", "7.json.set-aside", "notes.json", "8.txt"]:
            (store.folder() / name).write_text("{}", encoding="utf-8")
        assert store.numbers() == [9, 10]

    def test_a_missing_file_reads_as_none(self, tmp_path: Path) -> None:
        assert PullRequestWatchFile(SampleRepository().create(tmp_path)).read(42) is None

    @pytest.mark.parametrize(
        "content",
        [b"this is not json", b"", b"[1, 2]", b"{}", b'{"number": 42, "surprise": 1}', b"\xff\xfe"],
    )
    def test_a_file_that_does_not_load_is_refused(self, tmp_path: Path, content: bytes) -> None:
        store = PullRequestWatchFile(SampleRepository().create(tmp_path))
        store.folder().mkdir(parents=True)
        store.path(42).write_bytes(content)
        with pytest.raises(SEWatchFileUnreadable):
            store.read(42)

    def test_a_refused_file_is_neither_quoted_nor_logged(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        store = PullRequestWatchFile(SampleRepository().create(tmp_path))
        store.folder().mkdir(parents=True)
        store.path(42).write_text('{"number": "sentinel-secret-value"}', encoding="utf-8")
        with pytest.raises(SEWatchFileUnreadable) as raised:
            store.read(42)
        assert "sentinel-secret-value" not in str(raised.value)
        assert "sentinel-secret-value" not in caplog.text

    def test_a_broken_file_is_set_aside(self, tmp_path: Path) -> None:
        store = PullRequestWatchFile(SampleRepository().create(tmp_path))
        store.folder().mkdir(parents=True)
        store.path(42).write_text("broken", encoding="utf-8")
        moved = store.set_aside(42)
        assert moved == store.folder() / "42.json.set-aside"
        assert moved.read_text(encoding="utf-8") == "broken"
        assert store.read(42) is None
        assert store.numbers() == []

    def test_setting_aside_replaces_an_older_file_set_aside(self, tmp_path: Path) -> None:
        store = PullRequestWatchFile(SampleRepository().create(tmp_path))
        store.folder().mkdir(parents=True)
        for content in ["older", "newer"]:
            store.path(42).write_text(content, encoding="utf-8")
            moved = store.set_aside(42)
        assert moved.read_text(encoding="utf-8") == "newer"

    def test_a_file_that_cannot_be_set_aside_is_refused(self, tmp_path: Path) -> None:
        store = PullRequestWatchFile(SampleRepository().create(tmp_path))
        blocker = store.folder() / "42.json.set-aside"
        blocker.mkdir(parents=True)
        (blocker / "kept").write_text("kept", encoding="utf-8")
        store.path(42).write_text("broken", encoding="utf-8")
        with pytest.raises(SEWatchFileUnwritable):
            store.set_aside(42)

    def test_remove_says_whether_a_file_was_deleted(self, tmp_path: Path) -> None:
        store = PullRequestWatchFile(SampleRepository().create(tmp_path))
        store.write(a_watch())
        assert store.remove(42) is True
        assert not store.path(42).exists()
        assert store.remove(42) is False

    @pytest.mark.skipif(
        sys.platform == "win32" or os.geteuid() == 0,
        reason="Only a POSIX user other than root is refused by a read-only folder.",
    )
    def test_a_file_that_cannot_be_deleted_is_refused(self, tmp_path: Path) -> None:
        store = PullRequestWatchFile(SampleRepository().create(tmp_path))
        store.write(a_watch())
        store.folder().chmod(0o500)
        try:
            with pytest.raises(SEWatchFileUnwritable):
                store.remove(42)
        finally:
            store.folder().chmod(0o700)

    def test_a_write_where_the_folder_is_a_plain_file_is_refused(self, tmp_path: Path) -> None:
        repository = SampleRepository().create(tmp_path)
        (repository / ".git" / "hscaffold").write_text("not a folder", encoding="utf-8")
        with pytest.raises(SEWatchFileUnwritable):
            PullRequestWatchFile(repository).write(a_watch())

    def test_no_value_of_a_watch_is_logged(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        store = PullRequestWatchFile(SampleRepository().create(tmp_path))
        store.write(a_watch())
        store.read(42)
        store.numbers()
        store.set_aside(42)
        store.write(a_watch())
        store.remove(42)
        assert caplog.records
        assert [value for value in SENTINELS if value in caplog.text] == []
