from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.entry.entry import ManifestEntry
from hscaffold.model.engine.managed.manifest.entry.enums import ManifestOwner
from hscaffold.model.module.adoption.report.backup.backup import ReportBackup
from hscaffold.module.adoption.install.backup.backup import InstallBackup
from hscaffold.module.adoption.install.exception import SEInstallWriteError
from hscaffold.module.adoption.install.write.write import InstallWrite


class TestInstallWrite:
    RUN_ID: ClassVar[str] = "20261224-120000"
    ENGINE_VERSION: ClassVar[str] = "0.1.0"
    CONFIG_TEXT: ClassVar[str] = "# R\u00e9glages\r\nai-tool: claude-code\r\n"
    OLD_FIRST: ClassVar[bytes] = b"old first\r\n"
    OLD_LAST: ClassVar[bytes] = b"old last\n"
    TEAM_PATH: ClassVar[str] = ".claude/skills/deploy/SKILL.md"
    TEAM_CONTENT: ClassVar[bytes] = b"the team's own skill\r\n"

    def _file(self, path: str, content: bytes) -> Tuple[ManagedFile, bytes]:
        file = ManagedFile(path=path, tool="claude-code", kind=ManagedFileKind.RULE, template="rule.md")
        return file, content

    def _existing(self, root: Path, path: str, content: bytes) -> None:
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)

    def _replaced(self, root: Path) -> Tuple[InstallBackup, List[ReportBackup]]:
        self._existing(root, "a/replaced.md", self.OLD_FIRST)
        self._existing(root, "d/replaced.md", self.OLD_LAST)
        backup = InstallBackup(root, self.RUN_ID)
        return backup, backup.copy(["a/replaced.md", "d/replaced.md"])

    def _batch(self) -> List[Tuple[ManagedFile, bytes]]:
        return [
            self._file("a/replaced.md", b"new first\n"),
            self._file("b/created.md", b"created\n"),
            self._file("c/third.md", b"third\n"),
            self._file("d/replaced.md", b"new last\n"),
        ]

    def _team_entry(self, path: str, content: bytes) -> ManifestEntry:
        return ManifestEntry(
            path=path,
            tool="team",
            kind=ManagedFileKind.SKILL,
            template="none",
            hash=TextFile().digest(content),
            owner=ManifestOwner.TEAM,
        )

    def _assert_undone(self, root: Path, backup: InstallBackup) -> None:
        assert (root / "a/replaced.md").read_bytes() == self.OLD_FIRST
        assert (root / "d/replaced.md").read_bytes() == self.OLD_LAST
        assert not (root / "b/created.md").exists()
        assert (root / backup.path_of("a/replaced.md")).read_bytes() == self.OLD_FIRST
        assert (root / backup.path_of("d/replaced.md")).read_bytes() == self.OLD_LAST

    def _assert_reported(self, write: InstallWrite, error: SEInstallWriteError) -> None:
        assert sorted(write.restored) == ["a/replaced.md", "d/replaced.md"]
        assert "b/created.md" in write.removed
        assert not set(write.removed) & set(write.restored)
        for path in [*write.restored, *write.removed]:
            assert path in str(error)

    def test_a_batch_is_written_with_the_configuration_and_its_manifest(self, tmp_path: Path) -> None:
        backup, backups = self._replaced(tmp_path)
        files = self._batch()
        write = InstallWrite(tmp_path, self.ENGINE_VERSION, backup)
        manifest = write.write(files, self.CONFIG_TEXT, backups)
        for file, content in files:
            assert (tmp_path / file.path).read_bytes() == content
        assert (tmp_path / "harness.yaml").read_bytes() == self.CONFIG_TEXT.encode("utf-8")
        hashes = {entry.path: entry.hash for entry in manifest.files}
        assert hashes == {file.path: TextFile().digest(content) for file, content in files}
        assert write.restored == []
        assert write.removed == []

    def test_a_write_failing_at_the_third_file_is_undone(self, tmp_path: Path) -> None:
        backup, backups = self._replaced(tmp_path)
        (tmp_path / "c").write_bytes(b"a file where a folder is needed")
        write = InstallWrite(tmp_path, self.ENGINE_VERSION, backup)
        with pytest.raises(SEInstallWriteError) as raised:
            write.write(self._batch(), self.CONFIG_TEXT, backups)
        self._assert_undone(tmp_path, backup)
        assert not (tmp_path / "harness.yaml").exists()
        assert (tmp_path / "c").read_bytes() == b"a file where a folder is needed"
        self._assert_reported(write, raised.value)

    def test_a_configuration_that_cannot_be_written_undoes_the_batch(self, tmp_path: Path) -> None:
        backup, backups = self._replaced(tmp_path)
        (tmp_path / "harness.yaml").mkdir()
        write = InstallWrite(tmp_path, self.ENGINE_VERSION, backup)
        with pytest.raises(SEInstallWriteError) as raised:
            write.write(self._batch(), self.CONFIG_TEXT, backups)
        self._assert_undone(tmp_path, backup)
        assert not (tmp_path / "c/third.md").exists()
        assert "c/third.md" in write.removed
        self._assert_reported(write, raised.value)

    def test_an_owned_entry_is_listed_team_owned_and_its_file_is_not_written(self, tmp_path: Path) -> None:
        self._existing(tmp_path, self.TEAM_PATH, self.TEAM_CONTENT)
        entry = self._team_entry(self.TEAM_PATH, self.TEAM_CONTENT)
        write = InstallWrite(tmp_path, self.ENGINE_VERSION, InstallBackup(tmp_path, self.RUN_ID))
        manifest = write.write([self._file("b/created.md", b"created\n")], self.CONFIG_TEXT, [], [entry])
        assert (tmp_path / self.TEAM_PATH).read_bytes() == self.TEAM_CONTENT
        assert [item for item in manifest.files if item.path == self.TEAM_PATH] == [entry]
        assert [item.path for item in manifest.team_files] == [self.TEAM_PATH]
        assert [item.path for item in manifest.engine_files] == ["b/created.md"]
        assert ManifestFile().read(tmp_path) == manifest.model_copy(
            update={"files": sorted(manifest.files, key=lambda item: item.path)}
        )

    def test_an_owned_entry_never_creates_its_file(self, tmp_path: Path) -> None:
        write = InstallWrite(tmp_path, self.ENGINE_VERSION, InstallBackup(tmp_path, self.RUN_ID))
        entry = self._team_entry(self.TEAM_PATH, self.TEAM_CONTENT)
        manifest = write.write([], self.CONFIG_TEXT, [], [entry])
        assert not (tmp_path / self.TEAM_PATH).exists()
        assert manifest.is_team_owned(self.TEAM_PATH)

    def test_an_owned_entry_replaces_the_entry_of_the_same_path(self, tmp_path: Path) -> None:
        write = InstallWrite(tmp_path, self.ENGINE_VERSION, InstallBackup(tmp_path, self.RUN_ID))
        write.write([], self.CONFIG_TEXT, [], [self._team_entry(self.TEAM_PATH, b"before\n")])
        entry = self._team_entry(self.TEAM_PATH, self.TEAM_CONTENT)
        manifest = write.write([], self.CONFIG_TEXT, [], [entry])
        assert manifest.files == [entry]
        saved = ManifestFile().read(tmp_path)
        assert saved is not None
        assert saved.files == [entry]
