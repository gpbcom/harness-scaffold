from __future__ import annotations

# Standard library imports
import os
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.source.exception import SEPackSourceReadError
from hscaffold.extension.registry.source.store.store import PackStore


def build(folder: Path, files: Dict[str, bytes]) -> Path:
    for name, content in files.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    return folder


FILES: Dict[str, bytes] = {"b.txt": b"beta", "a/z.txt": b"zed", "a/y.txt": b"why"}


class TestPackStoreDigest:
    def test_the_ignored_parts_are_the_git_folder(self) -> None:
        assert PackStore.IGNORED == (".git",)

    def test_files_are_sorted_posix_paths_relative_to_the_folder(self, tmp_path: Path) -> None:
        build(tmp_path, FILES)
        assert PackStore(tmp_path).files(tmp_path) == ["a/y.txt", "a/z.txt", "b.txt"]

    def test_files_leave_out_the_git_folder_at_any_depth(self, tmp_path: Path) -> None:
        build(tmp_path, {**FILES, ".git/HEAD": b"ref", "sub/.git/config": b"x"})
        assert PackStore(tmp_path).files(tmp_path) == ["a/y.txt", "a/z.txt", "b.txt"]

    def test_the_hash_starts_with_the_algorithm_name(self, tmp_path: Path) -> None:
        build(tmp_path, FILES)
        value = PackStore(tmp_path).hash_of(tmp_path)
        assert value.startswith("sha256:")
        assert len(value) == len("sha256:") + 64

    def test_the_same_files_in_two_folders_give_the_same_hash(self, tmp_path: Path) -> None:
        first = build(tmp_path / "first", FILES)
        second = build(tmp_path / "second", FILES)
        assert PackStore(first).hash_of(first) == PackStore(second).hash_of(second)

    def test_the_git_folder_does_not_change_the_hash(self, tmp_path: Path) -> None:
        first = build(tmp_path / "first", FILES)
        second = build(tmp_path / "second", {**FILES, ".git/HEAD": b"ref"})
        assert PackStore(first).hash_of(first) == PackStore(second).hash_of(second)

    def test_one_changed_byte_changes_the_hash(self, tmp_path: Path) -> None:
        first = build(tmp_path / "first", FILES)
        second = build(tmp_path / "second", {**FILES, "b.txt": b"betb"})
        assert PackStore(first).hash_of(first) != PackStore(second).hash_of(second)

    def test_one_changed_name_changes_the_hash(self, tmp_path: Path) -> None:
        first = build(tmp_path / "first", {"one.txt": b"same"})
        second = build(tmp_path / "second", {"two.txt": b"same"})
        assert PackStore(first).hash_of(first) != PackStore(second).hash_of(second)

    def test_a_file_cannot_swallow_the_start_of_the_next(self, tmp_path: Path) -> None:
        first = build(tmp_path / "first", {"a": b"x", "b": b"yz"})
        second = build(tmp_path / "second", {"a": b"xy", "b": b"z"})
        assert PackStore(first).hash_of(first) != PackStore(second).hash_of(second)

    def test_an_empty_folder_has_a_hash(self, tmp_path: Path) -> None:
        assert PackStore(tmp_path).hash_of(tmp_path).startswith("sha256:")

    def test_an_unreadable_file_is_refused_naming_it(self, tmp_path: Path) -> None:
        build(tmp_path, {"good.txt": b"ok", "broken.txt": b"secret"})
        (tmp_path / "broken.txt").chmod(0)
        if os.access(tmp_path / "broken.txt", os.R_OK):
            pytest.skip("the file stays readable for this user")
        try:
            with pytest.raises(SEPackSourceReadError) as caught:
                PackStore(tmp_path).hash_of(tmp_path)
        finally:
            (tmp_path / "broken.txt").chmod(0o644)
        assert "broken.txt" in caught.value.cause

    def test_a_symbolic_link_is_refused_and_named(self, tmp_path: Path) -> None:
        outside = tmp_path / "outside.txt"
        outside.write_bytes(b"secret")
        folder = build(tmp_path / "pack", FILES)
        (folder / "a" / "link.md").symlink_to(outside)
        with pytest.raises(SEPackSourceReadError) as caught:
            PackStore(folder).hash_of(folder)
        assert "a/link.md" in caught.value.cause
        with pytest.raises(SEPackSourceReadError):
            PackStore(folder).files(folder)

    def test_a_link_to_a_folder_is_refused(self, tmp_path: Path) -> None:
        folder = build(tmp_path / "pack", FILES)
        (folder / "dir").symlink_to(tmp_path, target_is_directory=True)
        with pytest.raises(SEPackSourceReadError):
            PackStore(folder).files(folder)
