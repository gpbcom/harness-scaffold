from __future__ import annotations

import os
import stat
import sys
from pathlib import Path

import pytest

from hscaffold.core.file.tree.tree import FileTree


class TestFileTree:
    def _read_only(self, folder: Path) -> Path:
        objects = folder / ".git" / "objects"
        objects.mkdir(parents=True)
        (objects / "one.idx").write_text("one", encoding="utf-8")
        os.chmod(objects / "one.idx", stat.S_IREAD)
        os.chmod(objects, stat.S_IREAD | stat.S_IEXEC)
        return folder

    def test_a_folder_is_removed_with_what_it_holds(self, tmp_path: Path) -> None:
        (tmp_path / "pack" / "sub").mkdir(parents=True)
        (tmp_path / "pack" / "sub" / "one.txt").write_text("one", encoding="utf-8")
        FileTree().remove(tmp_path / "pack")
        assert list(tmp_path.iterdir()) == []

    def test_read_only_files_and_folders_are_removed(self, tmp_path: Path) -> None:
        FileTree().remove(self._read_only(tmp_path / "pack"))
        assert list(tmp_path.iterdir()) == []

    def test_discard_removes_read_only_files_and_folders(self, tmp_path: Path) -> None:
        assert FileTree().discard(self._read_only(tmp_path / "pack"))
        assert list(tmp_path.iterdir()) == []

    def test_a_missing_folder_is_refused_by_remove_and_fine_for_discard(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            FileTree().remove(tmp_path / "pack")
        assert FileTree().discard(tmp_path / "pack")

    @pytest.mark.skipif(sys.platform == "win32", reason="a symbolic link needs a right of its own on Windows")
    def test_the_target_of_a_link_keeps_its_rights_and_its_content(self, tmp_path: Path) -> None:
        target = tmp_path / "target.txt"
        target.write_text("kept", encoding="utf-8")
        os.chmod(target, stat.S_IREAD)
        folder = self._read_only(tmp_path / "pack")
        (folder / "link.txt").symlink_to(target)
        FileTree().remove(folder)
        assert stat.S_IMODE(target.stat().st_mode) == stat.S_IREAD
        assert target.read_text(encoding="utf-8") == "kept"
