from __future__ import annotations

import json
import logging
from pathlib import Path

import pytest

from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from hscaffold.module.board.move.exception import SEBoardMoveCacheUnwritable


def a_cache() -> BoardCache:
    return BoardCache.model_validate(
        {
            "entries": [
                {"roadmap-id": "E6.1", "column": None, "closed": False},
                {"roadmap-id": "T6.02", "column": "done", "closed": True},
            ],
            "pending": [{"roadmap-id": "T6.03", "state": "running"}],
        }
    )


def a_clone(root: Path) -> BoardCacheFile:
    (root / ".git").mkdir()
    return BoardCacheFile(root)


class TestBoardCacheFile:
    def test_the_path_is_under_the_git_folder_of_a_clone(self, tmp_path: Path) -> None:
        assert a_clone(tmp_path).path() == tmp_path / ".git" / "hscaffold" / "board-items.json"

    def test_the_path_follows_the_gitdir_line_of_a_worktree(self, tmp_path: Path) -> None:
        real = tmp_path / "main" / ".git" / "worktrees" / "wt"
        real.mkdir(parents=True)
        work = tmp_path / "wt"
        work.mkdir()
        (work / ".git").write_text(f"gitdir: {real}\n", encoding="utf-8")

        assert BoardCacheFile(work).path() == real / "hscaffold" / "board-items.json"

    def test_a_relative_gitdir_line_is_resolved_against_the_root(self, tmp_path: Path) -> None:
        (tmp_path / ".git").write_text("gitdir: elsewhere\n", encoding="utf-8")

        assert BoardCacheFile(tmp_path).path() == tmp_path / "elsewhere" / "hscaffold" / "board-items.json"

    def test_a_missing_file_reads_as_an_empty_cache(self, tmp_path: Path) -> None:
        assert a_clone(tmp_path).read() == BoardCache()

    @pytest.mark.parametrize(
        "content",
        [
            b"",
            b"this is not json",
            b"\xff\xfe",
            b"[1, 2]",
            b'{"entries": "T6.02"}',
            b'{"entries": [{"roadmap-id": "X1"}]}',
            b'{"entries": [], "surprise": 1}',
        ],
    )
    def test_a_damaged_file_reads_as_an_empty_cache(self, tmp_path: Path, content: bytes) -> None:
        cache_file = a_clone(tmp_path)
        cache_file.path().parent.mkdir()
        cache_file.path().write_bytes(content)

        assert cache_file.read() == BoardCache()

    def test_a_damaged_file_is_warned_about_without_its_content(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        cache_file = a_clone(tmp_path)
        cache_file.path().parent.mkdir()
        cache_file.path().write_text("a-content-never-logged", encoding="utf-8")

        with caplog.at_level(logging.DEBUG):
            cache_file.read()

        assert [record.levelno for record in caplog.records if record.levelno >= logging.WARNING] == [logging.WARNING]
        assert "a-content-never-logged" not in caplog.text

    def test_a_write_then_a_read_give_back_an_equal_cache(self, tmp_path: Path) -> None:
        a_clone(tmp_path).write(a_cache())

        assert BoardCacheFile(tmp_path).read() == a_cache()

    def test_the_bytes_are_the_sorted_indented_json_of_the_cache(self, tmp_path: Path) -> None:
        cache_file = a_clone(tmp_path)

        cache_file.write(a_cache())

        data = a_cache().model_dump(mode="json", by_alias=True)
        expected = json.dumps(data, indent=2, sort_keys=True) + "\n"
        assert cache_file.path().read_bytes() == expected.encode("utf-8")

    def test_the_file_has_kebab_case_keys_and_lf_line_ends_only(self, tmp_path: Path) -> None:
        cache_file = a_clone(tmp_path)

        cache_file.write(a_cache())

        data = cache_file.path().read_bytes()
        assert b"\r" not in data
        assert data.endswith(b"}\n")
        content = json.loads(data.decode("utf-8"))
        assert set(content["entries"][0]) == {"roadmap-id", "column", "closed"}
        assert set(content["pending"][0]) == {"roadmap-id", "state"}

    def test_a_write_where_the_folder_is_a_plain_file_is_refused(self, tmp_path: Path) -> None:
        cache_file = a_clone(tmp_path)
        (tmp_path / ".git" / "hscaffold").write_text("a-content-never-quoted", encoding="utf-8")

        with pytest.raises(SEBoardMoveCacheUnwritable) as caught:
            cache_file.write(a_cache())

        assert "board-items.json" in caught.value.cause
        beside_the_path = caught.value.message.replace(str(cache_file.path()), "")
        assert "a-content-never-quoted" not in beside_the_path
        assert "T6.02" not in beside_the_path
        assert isinstance(caught.value.__cause__, OSError)
