from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.modules.lifecycle.backups.backup_folder import BackupFolder
from hscaffold.modules.lifecycle.exceptions import SELifecycleBackupFailed

STAMP = "20260101T000000Z"


class TestBackupFolder:
    def test_the_folder_is_below_the_hscaffold_folder(self) -> None:
        assert BackupFolder.FOLDER == ".hscaffold/backups"

    def test_each_file_is_copied_under_the_stamp_with_its_bytes_and_path(self, tmp_path: Path) -> None:
        (tmp_path / "rules").mkdir()
        (tmp_path / "rules" / "one.md").write_bytes(b"one\r\n\x00")
        (tmp_path / "two.md").write_bytes(b"two\n")
        folder = BackupFolder(tmp_path).save(["rules/one.md", "two.md"], STAMP)
        assert folder == tmp_path / ".hscaffold" / "backups" / STAMP
        assert (folder / "rules" / "one.md").read_bytes() == b"one\r\n\x00"
        assert (folder / "two.md").read_bytes() == b"two\n"

    def test_the_source_is_left_as_it_was(self, tmp_path: Path) -> None:
        (tmp_path / "two.md").write_bytes(b"two\n")
        BackupFolder(tmp_path).save(["two.md"], STAMP)
        assert (tmp_path / "two.md").read_bytes() == b"two\n"

    def test_no_paths_write_and_create_nothing(self, tmp_path: Path) -> None:
        BackupFolder(tmp_path).save([], STAMP)
        assert list(tmp_path.iterdir()) == []

    def test_a_missing_source_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SELifecycleBackupFailed):
            BackupFolder(tmp_path).save(["absent.md"], STAMP)

    def test_a_source_that_is_a_folder_is_refused(self, tmp_path: Path) -> None:
        (tmp_path / "dir.md").mkdir()
        with pytest.raises(SELifecycleBackupFailed):
            BackupFolder(tmp_path).save(["dir.md"], STAMP)

    def test_a_destination_that_cannot_be_written_is_refused(self, tmp_path: Path) -> None:
        (tmp_path / "two.md").write_bytes(b"two\n")
        (tmp_path / ".hscaffold").write_bytes(b"in the way")
        with pytest.raises(SELifecycleBackupFailed):
            BackupFolder(tmp_path).save(["two.md"], STAMP)
