from __future__ import annotations

# Standard library imports
import hashlib
import os
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.file.digest.digest import FolderDigest
from hscaffold.core.file.digest.exception import SEFolderDigestLinkError, SEFolderDigestReadError
from hscaffold.extension.registry.source.store.store import PackStore


class TestFolderDigest:
    @staticmethod
    def a_folder(folder: Path, files: Dict[str, bytes]) -> Path:
        for name, content in files.items():
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            (folder / name).write_bytes(content)
        return folder

    @staticmethod
    def a_link(link: Path, target: Path) -> None:
        try:
            link.symlink_to(target, target_is_directory=target.is_dir())
        except (OSError, NotImplementedError):
            pytest.skip("Symbolic links cannot be made here.")

    def test_the_files_are_sorted_posix_paths_with_git_left_out_at_any_depth(self, tmp_path: Path) -> None:
        folder = self.a_folder(
            tmp_path / "pack",
            {
                "z.txt": b"z",
                "a/b.txt": b"b",
                "a-b.txt": b"c",
                ".git/config": b"x",
                "a/.git/HEAD": b"y",
                ".gitignore": b"w",
            },
        )
        (folder / "empty").mkdir()
        assert FolderDigest().files(folder) == [".gitignore", "a-b.txt", "a/b.txt", "z.txt"]

    @pytest.mark.parametrize("target", ["outside.txt", "outside"])
    def test_a_symbolic_link_is_refused(self, tmp_path: Path, target: str) -> None:
        self.a_folder(tmp_path, {"outside.txt": b"o", "outside/o.txt": b"o"})
        folder = self.a_folder(tmp_path / "pack", {"a.txt": b"a"})
        self.a_link(folder / "link", tmp_path / target)
        with pytest.raises(SEFolderDigestLinkError):
            FolderDigest().files(folder)
        with pytest.raises(SEFolderDigestLinkError):
            FolderDigest().hash_of(folder)

    def test_an_unreadable_file_is_refused(self, tmp_path: Path) -> None:
        folder = self.a_folder(tmp_path / "pack", {"a.txt": b"a"})
        (folder / "a.txt").chmod(0)
        if os.access(folder / "a.txt", os.R_OK):
            pytest.skip("A file cannot be made unreadable here.")
        with pytest.raises(SEFolderDigestReadError):
            FolderDigest().hash_of(folder)

    def test_the_hash_feeds_each_path_size_and_content_in_order(self, tmp_path: Path) -> None:
        folder = self.a_folder(tmp_path / "pack", {"sub/b.txt": b"two\r\n", "a.txt": b"one", ".git/x": b"no"})
        expected = hashlib.sha256(b"a.txt\x003\x00one" + b"sub/b.txt\x005\x00two\r\n").hexdigest()
        assert FolderDigest().hash_of(folder) == f"sha256:{expected}"

    def test_the_hash_is_the_one_of_the_pack_store(self, tmp_path: Path) -> None:
        folder = self.a_folder(
            tmp_path / "pack",
            {"harness.yaml": b"locked: []\n", "overrides/r\u00e9gle.md": b"\0\xff"},
        )
        assert FolderDigest().hash_of(folder) == PackStore(tmp_path).hash_of(folder)

    def test_a_changed_file_changes_the_hash(self, tmp_path: Path) -> None:
        folder = self.a_folder(tmp_path / "pack", {"a.txt": b"one"})
        before = FolderDigest().hash_of(folder)
        (folder / "a.txt").write_bytes(b"two")
        assert FolderDigest().hash_of(folder) != before
