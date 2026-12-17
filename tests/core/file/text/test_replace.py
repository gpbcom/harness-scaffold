from __future__ import annotations

import os
from pathlib import Path

import pytest

from hscaffold.core.file.text.exception import SETextFileUnwritable
from hscaffold.core.file.text.text import TextFile


class TestReplace:
    def test_the_temporary_path_is_beside_the_target_and_ends_with_the_suffix(self, tmp_path: Path) -> None:
        target = tmp_path / "a" / "harness.yaml"

        temporary = TextFile().temporary_path(target)

        assert temporary.parent == target.parent
        assert temporary.name == "harness.yaml.hscaffold-tmp"
        assert temporary.name.endswith(".hscaffold-tmp")

    def test_a_replace_creates_the_folders_and_the_exact_bytes_and_returns_true(self, tmp_path: Path) -> None:
        target = tmp_path / "one" / "two" / "file.bin"
        text_file = TextFile()

        written = text_file.replace(target, b"\x00abc\xff")

        assert written is True
        assert target.read_bytes() == b"\x00abc\xff"
        assert not text_file.temporary_path(target).exists()
        assert [path.name for path in target.parent.iterdir()] == ["file.bin"]

    def test_a_second_replace_with_the_same_bytes_returns_false_and_keeps_the_mtime(self, tmp_path: Path) -> None:
        target = tmp_path / "file.txt"
        text_file = TextFile()
        text_file.replace(target, b"same")
        os.utime(target, ns=(1_000_000_000, 1_000_000_000))
        before = target.stat().st_mtime_ns

        written = text_file.replace(target, b"same")

        assert written is False
        assert target.stat().st_mtime_ns == before

    def test_new_bytes_replace_the_old_ones(self, tmp_path: Path) -> None:
        target = tmp_path / "file.txt"
        text_file = TextFile()
        text_file.replace(target, b"old")

        written = text_file.replace(target, b"new")

        assert written is True
        assert target.read_bytes() == b"new"
        assert not text_file.temporary_path(target).exists()

    def test_an_unwritable_folder_is_refused_and_leaves_no_temporary_file(self, tmp_path: Path) -> None:
        blocker = tmp_path / "folder"
        blocker.write_bytes(b"a regular file")
        target = blocker / "file.txt"
        text_file = TextFile()

        with pytest.raises(SETextFileUnwritable) as raised:
            text_file.replace(target, b"content")

        assert str(target) in str(raised.value)
        assert not text_file.temporary_path(target).exists()
        assert blocker.read_bytes() == b"a regular file"
        assert [path.name for path in tmp_path.iterdir()] == ["folder"]

    def test_remove_leftovers_removes_only_the_listed_temporary_files_in_order(self, tmp_path: Path) -> None:
        text_file = TextFile()
        (tmp_path / "sub").mkdir()
        (tmp_path / "a.txt").write_bytes(b"a")
        (tmp_path / "sub" / "b.txt").write_bytes(b"b")
        (tmp_path / "c.txt").write_bytes(b"c")
        leftover_b = text_file.temporary_path(tmp_path / "sub" / "b.txt")
        leftover_a = text_file.temporary_path(tmp_path / "a.txt")
        unlisted = text_file.temporary_path(tmp_path / "c.txt")
        for leftover in (leftover_a, leftover_b, unlisted):
            leftover.write_bytes(b"partial")
        other = tmp_path / "other.txt"
        other.write_bytes(b"other")

        removed = text_file.remove_leftovers(tmp_path, ["sub/b.txt", "missing.txt", "a.txt"])

        assert removed == [leftover_b, leftover_a]
        assert not leftover_a.exists()
        assert not leftover_b.exists()
        assert unlisted.exists()
        assert other.read_bytes() == b"other"
        assert (tmp_path / "a.txt").read_bytes() == b"a"
        assert (tmp_path / "sub" / "b.txt").read_bytes() == b"b"
        assert (tmp_path / "c.txt").read_bytes() == b"c"

    def test_remove_leftovers_ignores_paths_with_no_leftover(self, tmp_path: Path) -> None:
        (tmp_path / "a.txt").write_bytes(b"a")

        removed = TextFile().remove_leftovers(tmp_path, ["a.txt", "nothing/here.txt"])

        assert removed == []
        assert (tmp_path / "a.txt").read_bytes() == b"a"

    def test_replace_text_returns_true_then_false_on_the_same_text(self, tmp_path: Path) -> None:
        path = tmp_path / "deep" / "a.md"
        text_file = TextFile()

        assert text_file.replace_text(path, "hello\n") is True
        before = path.stat().st_mtime_ns
        assert text_file.replace_text(path, "hello\n") is False

        assert path.read_bytes() == b"hello\n"
        assert path.stat().st_mtime_ns == before

    def test_replace_text_leaves_no_temporary_file(self, tmp_path: Path) -> None:
        path = tmp_path / "a.md"
        TextFile().replace_text(path, "hello\n")
        TextFile().replace_text(path, "changed\n")

        assert [item.name for item in tmp_path.iterdir()] == ["a.md"]
        assert not Path(str(path) + TextFile.TEMPORARY_SUFFIX).exists()

    def test_a_folder_as_target_is_refused_and_left_as_it_was(self, tmp_path: Path) -> None:
        target = tmp_path / "folder"
        target.mkdir()
        (target / "kept.txt").write_text("kept", encoding="utf-8")

        with pytest.raises(SETextFileUnwritable):
            TextFile().replace_text(target, "text\n")

        assert (target / "kept.txt").read_text(encoding="utf-8") == "kept"
        assert not Path(str(target) + TextFile.TEMPORARY_SUFFIX).exists()

    def test_remove_deletes_a_file_and_ignores_a_missing_one(self, tmp_path: Path) -> None:
        path = tmp_path / "a.md"
        path.write_text("x", encoding="utf-8")
        text_file = TextFile()

        text_file.remove(path)
        text_file.remove(path)

        assert not path.exists()

    def test_replace_text_writes_the_normalised_text(self, tmp_path: Path) -> None:
        path = tmp_path / "a.md"

        TextFile().replace_text(path, "\ufeffone\r\ntwo\rthree\n")

        assert path.read_bytes() == b"one\ntwo\nthree\n"
