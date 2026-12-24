from __future__ import annotations

# Standard library imports
import errno
import hashlib
from pathlib import Path
from typing import ClassVar, Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.adoption.install.backup.backup import InstallBackup
from hscaffold.module.adoption.install.exception import SEInstallBackupError


class TestInstallBackup:
    RUN_ID: ClassVar[str] = "20261224-120000"
    ORIGINALS: ClassVar[Dict[str, bytes]] = {
        "notes.md": b"first line\r\nsecond line\r\n",
        "docs/deep/guide.md": b"\xef\xbb\xbfguide \xc3\xa9\n",
        "data.bin": bytes(range(256)),
    }

    def _project(self, root: Path) -> List[str]:
        for relative, content in self.ORIGINALS.items():
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        return list(self.ORIGINALS)

    def _corrupting_copier(self, source: Path, target: Path) -> None:
        target.write_bytes(source.read_bytes() + b"corrupted")

    def _failing_copier(self, source: Path, target: Path) -> None:
        raise OSError(errno.ENOSPC, "No space left on device")

    def _assert_originals_unchanged(self, root: Path) -> None:
        for relative, content in self.ORIGINALS.items():
            assert (root / relative).read_bytes() == content

    def test_the_backup_folder_is_named_after_the_run(self, tmp_path: Path) -> None:
        backup = InstallBackup(tmp_path, self.RUN_ID)
        assert backup.folder() == f".hscaffold/adoption/backups/{self.RUN_ID}"

    def test_the_backup_path_of_a_file_keeps_its_folders_with_forward_slashes(self, tmp_path: Path) -> None:
        backup = InstallBackup(tmp_path, self.RUN_ID)
        expected = f".hscaffold/adoption/backups/{self.RUN_ID}/docs/deep/guide.md"
        assert backup.path_of("docs/deep/guide.md") == expected

    def test_every_file_is_copied_with_the_same_bytes(self, tmp_path: Path) -> None:
        paths = self._project(tmp_path)
        backup = InstallBackup(tmp_path, self.RUN_ID)
        backups = backup.copy(paths)
        assert [item.original for item in backups] == paths
        for item in backups:
            content = self.ORIGINALS[item.original]
            assert item.backup == backup.path_of(item.original)
            assert (tmp_path / item.backup).read_bytes() == content
            assert item.sha256 == hashlib.sha256(content).hexdigest()
        self._assert_originals_unchanged(tmp_path)

    def test_a_copy_that_differs_from_its_original_is_refused(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        backup = InstallBackup(tmp_path, self.RUN_ID, copier=self._corrupting_copier)
        with pytest.raises(SEInstallBackupError) as raised:
            backup.copy(["notes.md"])
        assert "notes.md" in str(raised.value)
        assert "differ" in str(raised.value)
        self._assert_originals_unchanged(tmp_path)

    def test_a_copy_that_fails_names_the_file_and_the_cause(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        backup = InstallBackup(tmp_path, self.RUN_ID, copier=self._failing_copier)
        with pytest.raises(SEInstallBackupError) as raised:
            backup.copy(["notes.md"])
        message = str(raised.value)
        assert "notes.md" in message
        assert "OSError" in message or "No space left on device" in message
        assert isinstance(raised.value.__cause__, OSError)
        self._assert_originals_unchanged(tmp_path)

    def test_a_missing_original_is_refused_and_the_copies_made_stay(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        backup = InstallBackup(tmp_path, self.RUN_ID)
        with pytest.raises(SEInstallBackupError) as raised:
            backup.copy(["notes.md", "absent.md"])
        assert "absent.md" in str(raised.value)
        assert (tmp_path / backup.path_of("notes.md")).read_bytes() == self.ORIGINALS["notes.md"]

    def test_restoring_puts_the_original_bytes_back(self, tmp_path: Path) -> None:
        paths = self._project(tmp_path)
        backup = InstallBackup(tmp_path, self.RUN_ID)
        backups = backup.copy(paths)
        for relative in paths:
            (tmp_path / relative).write_bytes(b"replaced")
        assert backup.restore(backups) == paths
        self._assert_originals_unchanged(tmp_path)

    def test_a_file_that_cannot_be_restored_is_left_out(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        backup = InstallBackup(tmp_path, self.RUN_ID)
        backups = backup.copy(["notes.md", "data.bin"])
        (tmp_path / backup.path_of("notes.md")).unlink()
        (tmp_path / "data.bin").write_bytes(b"replaced")
        assert backup.restore(backups) == ["data.bin"]
        assert (tmp_path / "data.bin").read_bytes() == self.ORIGINALS["data.bin"]
