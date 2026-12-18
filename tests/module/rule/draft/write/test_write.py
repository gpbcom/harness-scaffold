from __future__ import annotations

from pathlib import Path
from typing import Dict

import pytest

from hscaffold.core.file.text.exception import SETextFileError
from hscaffold.module.rule.draft.write.write import RuleDraftWrite


class TestRuleDraftWrite:
    def test_new_files_and_their_missing_folders_are_created(self, tmp_path: Path) -> None:
        files = {tmp_path / "a" / "b" / "one.md": "one\n", tmp_path / "two.md": "two\n"}
        RuleDraftWrite().apply(files)
        assert (tmp_path / "a" / "b" / "one.md").read_text(encoding="utf-8") == "one\n"
        assert (tmp_path / "two.md").read_text(encoding="utf-8") == "two\n"

    def test_an_existing_file_is_replaced(self, tmp_path: Path) -> None:
        target = tmp_path / "rule.md"
        target.write_bytes(b"old\n")
        RuleDraftWrite().apply({target: "new\n"})
        assert target.read_bytes() == b"new\n"

    def test_undo_gives_back_the_exact_bytes_of_a_replaced_file(self, tmp_path: Path) -> None:
        target = tmp_path / "rule.md"
        target.write_bytes(b"old\r\nlines\r\n")
        write = RuleDraftWrite()
        write.apply({target: "new\n"})
        write.undo()
        assert target.read_bytes() == b"old\r\nlines\r\n"

    def test_undo_removes_the_created_files_and_the_folders_it_created(self, tmp_path: Path) -> None:
        created = tmp_path / "a" / "b" / "one.md"
        write = RuleDraftWrite()
        write.apply({created: "one\n"})
        write.undo()
        assert not created.exists()
        assert not (tmp_path / "a").exists()
        assert tmp_path.is_dir()

    def test_undo_leaves_a_folder_that_held_something_else(self, tmp_path: Path) -> None:
        folder = tmp_path / "a"
        folder.mkdir()
        other = folder / "other.md"
        other.write_bytes(b"keep\n")
        created = folder / "sub" / "one.md"
        write = RuleDraftWrite()
        write.apply({created: "one\n"})
        write.undo()
        assert other.read_bytes() == b"keep\n"
        assert not created.exists()
        assert not (folder / "sub").exists()
        assert folder.is_dir()

    def test_undo_keeps_a_folder_it_created_when_it_is_no_longer_empty(self, tmp_path: Path) -> None:
        created = tmp_path / "a" / "one.md"
        write = RuleDraftWrite()
        write.apply({created: "one\n"})
        stranger = tmp_path / "a" / "stranger.md"
        stranger.write_bytes(b"keep\n")
        write.undo()
        assert not created.exists()
        assert stranger.read_bytes() == b"keep\n"

    def test_undo_twice_does_nothing_more(self, tmp_path: Path) -> None:
        target = tmp_path / "rule.md"
        target.write_bytes(b"old\r\n")
        write = RuleDraftWrite()
        write.apply({target: "new\n", tmp_path / "x" / "new.md": "n\n"})
        write.undo()
        target.write_bytes(b"changed afterwards\n")
        write.undo()
        assert target.read_bytes() == b"changed afterwards\n"
        assert not (tmp_path / "x").exists()

    def test_undo_before_apply_does_nothing(self, tmp_path: Path) -> None:
        target = tmp_path / "rule.md"
        target.write_bytes(b"old\n")
        RuleDraftWrite().undo()
        assert target.read_bytes() == b"old\n"
        assert sorted(path.name for path in tmp_path.iterdir()) == ["rule.md"]

    def test_a_file_that_cannot_be_written_undoes_the_others_and_raises(self, tmp_path: Path) -> None:
        replaced = tmp_path / "rule.md"
        replaced.write_bytes(b"old\r\n")
        blocker = tmp_path / "blocker"
        blocker.write_bytes(b"i am a file\n")
        files: Dict[Path, str] = {
            replaced: "new\n",
            tmp_path / "fresh" / "one.md": "one\n",
            blocker / "child.md": "child\n",
        }
        with pytest.raises((SETextFileError, OSError)):
            RuleDraftWrite().apply(files)
        assert replaced.read_bytes() == b"old\r\n"
        assert blocker.read_bytes() == b"i am a file\n"
        assert sorted(path.name for path in tmp_path.iterdir()) == ["blocker", "rule.md"]
