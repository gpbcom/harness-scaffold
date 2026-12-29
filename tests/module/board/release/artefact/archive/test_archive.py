from __future__ import annotations

import os
import tarfile
import zipfile
from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.model.core.config.release.artefact.config import ReleaseArtefactConfig
from hscaffold.module.board.release.artefact.archive.archive import ArtefactArchive
from hscaffold.module.board.release.artefact.exception import SEArtefactFileMissingError


class TestArtefactArchive:
    PATHS = ["README.md", "guide", "assets/*.txt", "guide/start.md"]

    MEMBERS = ["README.md", "assets/a.txt", "assets/b.txt", "guide/deep/end.md", "guide/start.md"]

    FILES: Dict[str, bytes] = {
        "README.md": b"# Sample\n",
        "assets/b.txt": b"second\r\nline\r\n",
        "assets/a.txt": "première\n".encode(),
        "assets/skipped.bin": b"\x00\x01",
        "guide/start.md": b"start\n",
        "guide/deep/end.md": b"end\n",
        "unlisted.md": b"not listed\n",
    }

    def a_project(self, root: Path, time_s: int = 1_700_000_000, mode: int = 0o644) -> Path:
        for member, content in self.FILES.items():
            path = root / member
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
            path.chmod(mode)
            os.utime(path, (time_s, time_s))
        return root

    def an_artefact(self, paths: List[str], folder: str = ".") -> ReleaseArtefactConfig:
        return ReleaseArtefactConfig.model_validate(
            {"name": "docs", "kind": "archive", "folder": folder, "paths": paths}
        )

    def the_archives(self, root: Path, out_dir: Path) -> List[Path]:
        return ArtefactArchive().make(root, self.an_artefact(self.PATHS), "1.2.0", out_dir)

    def test_the_members_are_the_files_of_the_paths_sorted_and_listed_once(self, tmp_path: Path) -> None:
        root = self.a_project(tmp_path / "project")

        assert ArtefactArchive().members(root, self.an_artefact(self.PATHS)) == self.MEMBERS

    def test_the_members_are_relative_to_the_folder_of_the_artefact(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        self.a_project(root / "site")

        members = ArtefactArchive().members(root, self.an_artefact(["guide"], folder="site"))

        assert members == ["guide/deep/end.md", "guide/start.md"]

    @pytest.mark.parametrize("path", ["absent.md", "empty", "assets/*.png"])
    def test_a_path_that_gives_no_file_is_refused(self, tmp_path: Path, path: str) -> None:
        root = self.a_project(tmp_path / "project")
        (root / "empty").mkdir()

        with pytest.raises(SEArtefactFileMissingError):
            ArtefactArchive().members(root, self.an_artefact(["README.md", path]))

    def test_no_archive_is_made_of_a_path_that_gives_no_file(self, tmp_path: Path) -> None:
        root = self.a_project(tmp_path / "project")

        with pytest.raises(SEArtefactFileMissingError):
            ArtefactArchive().make(root, self.an_artefact(["absent.md"]), "1.2.0", tmp_path / "out")

    def test_make_returns_the_tar_then_the_zip_in_a_folder_it_creates(self, tmp_path: Path) -> None:
        root = self.a_project(tmp_path / "project")
        out_dir = tmp_path / "build" / "artefacts"

        archives = self.the_archives(root, out_dir)

        assert archives == [out_dir / "docs-1.2.0.tar.gz", out_dir / "docs-1.2.0.zip"]
        assert all(archive.is_file() for archive in archives)

    def test_the_tar_holds_each_member_under_the_versioned_folder(self, tmp_path: Path) -> None:
        root = self.a_project(tmp_path / "project")

        tar_path = self.the_archives(root, tmp_path / "out")[0]

        with tarfile.open(tar_path, "r:gz", encoding="utf-8") as archive:
            assert archive.getnames() == [f"docs-1.2.0/{member}" for member in self.MEMBERS]
            for member in self.MEMBERS:
                extracted = archive.extractfile(f"docs-1.2.0/{member}")
                assert extracted is not None
                assert extracted.read() == self.FILES[member]

    def test_the_zip_holds_each_member_under_the_versioned_folder(self, tmp_path: Path) -> None:
        root = self.a_project(tmp_path / "project")

        zip_path = self.the_archives(root, tmp_path / "out")[1]

        with zipfile.ZipFile(zip_path) as archive:
            assert archive.namelist() == [f"docs-1.2.0/{member}" for member in self.MEMBERS]
            for member in self.MEMBERS:
                assert archive.read(f"docs-1.2.0/{member}") == self.FILES[member]

    def test_every_tar_member_has_the_same_time_owner_and_mode(self, tmp_path: Path) -> None:
        root = self.a_project(tmp_path / "project", mode=0o755)

        tar_path = self.the_archives(root, tmp_path / "out")[0]

        with tarfile.open(tar_path, "r:gz", encoding="utf-8") as archive:
            for member in archive.getmembers():
                assert (member.mtime, member.uid, member.gid) == (315532800, 0, 0)
                assert (member.uname, member.gname, member.mode) == ("", "", 0o644)

    def test_the_gzip_header_holds_no_time_and_no_file_name(self, tmp_path: Path) -> None:
        root = self.a_project(tmp_path / "project")

        header = self.the_archives(root, tmp_path / "out")[0].read_bytes()[:10]

        assert header[3] & 0x08 == 0
        assert header[4:8] == bytes(4)

    def test_every_zip_entry_has_the_same_date_system_and_mode(self, tmp_path: Path) -> None:
        root = self.a_project(tmp_path / "project", mode=0o755)

        zip_path = self.the_archives(root, tmp_path / "out")[1]

        with zipfile.ZipFile(zip_path) as archive:
            for entry in archive.infolist():
                assert entry.date_time == (1980, 1, 1, 0, 0, 0)
                assert entry.create_system == 3
                assert entry.external_attr == 0o644 << 16
                assert entry.compress_type == zipfile.ZIP_DEFLATED

    def test_two_runs_give_the_same_bytes(self, tmp_path: Path) -> None:
        root = self.a_project(tmp_path / "project")

        first = [archive.read_bytes() for archive in self.the_archives(root, tmp_path / "first")]
        second = [archive.read_bytes() for archive in self.the_archives(root, tmp_path / "second")]

        assert first == second

    def test_two_copies_of_a_project_give_the_same_bytes(self, tmp_path: Path) -> None:
        older = self.a_project(tmp_path / "older", time_s=1_600_000_000, mode=0o600)
        newer = self.a_project(tmp_path / "elsewhere" / "newer", time_s=1_750_000_000, mode=0o755)

        first = [archive.read_bytes() for archive in self.the_archives(older, tmp_path / "first")]
        second = [archive.read_bytes() for archive in self.the_archives(newer, tmp_path / "second")]

        assert first == second
