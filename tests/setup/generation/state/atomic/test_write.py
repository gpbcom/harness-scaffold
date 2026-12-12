from __future__ import annotations

import os
from pathlib import Path

import pytest

from hscaffold.module.setup.generation.state.atomic.exception import SEAtomicWriteUnwritable
from hscaffold.module.setup.generation.state.atomic.write import AtomicWrite


class TestAtomicWrite:
    def test_the_temporary_path_is_beside_the_target_and_ends_with_the_suffix(self, tmp_path: Path) -> None:
        target = tmp_path / "a" / "harness.yaml"

        temporary = AtomicWrite().temporary_path(target)

        assert temporary.parent == target.parent
        assert temporary.name == "harness.yaml.hscaffold-tmp"
        assert temporary.name.endswith(".hscaffold-tmp")

    def test_a_write_creates_the_folders_and_the_exact_bytes_and_returns_true(self, tmp_path: Path) -> None:
        target = tmp_path / "one" / "two" / "file.bin"
        writer = AtomicWrite()

        written = writer.write(target, b"\x00abc\xff")

        assert written is True
        assert target.read_bytes() == b"\x00abc\xff"
        assert not writer.temporary_path(target).exists()
        assert [path.name for path in target.parent.iterdir()] == ["file.bin"]

    def test_a_second_write_of_the_same_bytes_returns_false_and_keeps_the_mtime(self, tmp_path: Path) -> None:
        target = tmp_path / "file.txt"
        writer = AtomicWrite()
        writer.write(target, b"same")
        os.utime(target, ns=(1_000_000_000, 1_000_000_000))
        before = target.stat().st_mtime_ns

        written = writer.write(target, b"same")

        assert written is False
        assert target.stat().st_mtime_ns == before

    def test_writing_new_bytes_replaces_the_old_ones(self, tmp_path: Path) -> None:
        target = tmp_path / "file.txt"
        writer = AtomicWrite()
        writer.write(target, b"old")

        written = writer.write(target, b"new")

        assert written is True
        assert target.read_bytes() == b"new"
        assert not writer.temporary_path(target).exists()

    def test_an_unwritable_folder_is_refused_and_leaves_no_temporary_file(self, tmp_path: Path) -> None:
        blocker = tmp_path / "folder"
        blocker.write_bytes(b"a regular file")
        target = blocker / "file.txt"
        writer = AtomicWrite()

        with pytest.raises(SEAtomicWriteUnwritable) as raised:
            writer.write(target, b"content")

        assert str(target) in str(raised.value)
        assert not writer.temporary_path(target).exists()
        assert blocker.read_bytes() == b"a regular file"
        assert [path.name for path in tmp_path.iterdir()] == ["folder"]

    def test_remove_leftovers_removes_only_the_listed_temporary_files_in_order(self, tmp_path: Path) -> None:
        writer = AtomicWrite()
        (tmp_path / "sub").mkdir()
        (tmp_path / "a.txt").write_bytes(b"a")
        (tmp_path / "sub" / "b.txt").write_bytes(b"b")
        (tmp_path / "c.txt").write_bytes(b"c")
        leftover_b = writer.temporary_path(tmp_path / "sub" / "b.txt")
        leftover_a = writer.temporary_path(tmp_path / "a.txt")
        unlisted = writer.temporary_path(tmp_path / "c.txt")
        for leftover in (leftover_a, leftover_b, unlisted):
            leftover.write_bytes(b"partial")
        other = tmp_path / "other.txt"
        other.write_bytes(b"other")

        removed = writer.remove_leftovers(tmp_path, ["sub/b.txt", "missing.txt", "a.txt"])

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

        removed = AtomicWrite().remove_leftovers(tmp_path, ["a.txt", "nothing/here.txt"])

        assert removed == []
        assert (tmp_path / "a.txt").read_bytes() == b"a"
