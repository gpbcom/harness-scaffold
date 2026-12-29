from __future__ import annotations

import json
import re
import tarfile
import zipfile
from io import BytesIO
from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.module.board.release.artefact.exception import (
    SEArtefactMetadataUnreadableError,
    SEArtefactVersionMismatchError,
)
from hscaffold.module.board.release.artefact.version.version import ArtefactVersionCheck


class TestArtefactVersionCheck:
    @staticmethod
    def _a_wheel(folder: Path, name: str, version: str) -> Path:
        path = folder / name
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr(
                f"demo-{version}.dist-info/METADATA",
                f"Metadata-Version: 2.1\nName: demo\nVersion: {version}\n",
            )
        return path

    @staticmethod
    def _a_tarball(folder: Path, name: str, members: Dict[str, str]) -> Path:
        path = folder / name
        with tarfile.open(path, "w:gz", encoding="utf-8") as archive:
            for member, text in members.items():
                content = text.encode("utf-8")
                info = tarfile.TarInfo(member)
                info.size = len(content)
                archive.addfile(info, BytesIO(content))
        return path

    def _an_sdist(self, folder: Path, name: str, version: str) -> Path:
        text = f"Metadata-Version: 2.1\nName: demo\nVersion: {version}\n"
        return self._a_tarball(folder, name, {f"demo-{version}/PKG-INFO": text})

    def _an_npm_tarball(self, folder: Path, name: str, version: str) -> Path:
        text = json.dumps({"name": "demo", "version": version})
        return self._a_tarball(folder, name, {"package/package.json": text})

    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("demo-1.2.0-py3-none-any.whl", ["1.2.0"]),
            ("demo-1.2.0.tar.gz", ["1.2.0"]),
            ("app", []),
            ("lib-x86_64.so", []),
        ],
    )
    def test_the_versions_of_a_file_name_are_found(self, name: str, expected: List[str]) -> None:
        assert ArtefactVersionCheck().name_versions(name) == expected

    def test_the_version_of_a_wheel_is_read_from_its_metadata(self, tmp_path: Path) -> None:
        wheel = self._a_wheel(tmp_path, "demo-1.2.0-py3-none-any.whl", "1.2.0")

        assert ArtefactVersionCheck().metadata_version(wheel) == "1.2.0"

    def test_the_version_of_a_source_distribution_is_read_from_its_package_information(self, tmp_path: Path) -> None:
        sdist = self._an_sdist(tmp_path, "demo-1.2.0.tar.gz", "1.2.0")

        assert ArtefactVersionCheck().metadata_version(sdist) == "1.2.0"

    def test_the_version_of_an_npm_tarball_is_read_from_its_manifest(self, tmp_path: Path) -> None:
        tarball = self._an_npm_tarball(tmp_path, "demo-1.2.0.tgz", "1.2.0")

        assert ArtefactVersionCheck().metadata_version(tarball) == "1.2.0"

    def test_another_file_has_no_metadata_version(self, tmp_path: Path) -> None:
        binary = tmp_path / "app"
        binary.write_bytes(b"binary")

        assert ArtefactVersionCheck().metadata_version(binary) is None

    def test_an_archive_without_package_information_has_no_metadata_version(self, tmp_path: Path) -> None:
        archive = self._a_tarball(tmp_path, "demo-1.2.0.tar.gz", {"demo-1.2.0/README.md": "demo"})

        assert ArtefactVersionCheck().metadata_version(archive) is None

    @pytest.mark.parametrize("name", ["demo-1.2.0-py3-none-any.whl", "demo-1.2.0.tar.gz", "demo-1.2.0.tgz"])
    def test_a_package_file_that_is_no_archive_is_refused(self, tmp_path: Path, name: str) -> None:
        path = tmp_path / name
        path.write_bytes(b"not an archive")

        with pytest.raises(SEArtefactMetadataUnreadableError):
            ArtefactVersionCheck().metadata_version(path)

    def test_package_metadata_without_a_version_is_refused(self, tmp_path: Path) -> None:
        sdist = self._a_tarball(tmp_path, "demo-1.2.0.tar.gz", {"demo-1.2.0/PKG-INFO": "Name: demo\n"})

        with pytest.raises(SEArtefactMetadataUnreadableError):
            ArtefactVersionCheck().metadata_version(sdist)

    def test_files_that_give_the_release_version_pass(self, tmp_path: Path) -> None:
        binary = tmp_path / "app"
        binary.write_bytes(b"binary")
        files = [
            self._a_wheel(tmp_path, "demo-1.2.0-py3-none-any.whl", "1.2.0"),
            self._an_sdist(tmp_path, "demo-1.2.0.tar.gz", "1.2.0"),
            self._an_npm_tarball(tmp_path, "demo-1.2.0.tgz", "1.2.0"),
            binary,
        ]

        ArtefactVersionCheck().check(files, "1.2.0")

    def test_a_file_named_with_another_version_is_refused(self, tmp_path: Path) -> None:
        good = self._an_sdist(tmp_path, "demo-1.2.0.tar.gz", "1.2.0")
        wrong = self._an_sdist(tmp_path, "demo-1.3.0.tar.gz", "1.2.0")

        with pytest.raises(SEArtefactVersionMismatchError, match=re.escape("demo-1.3.0.tar.gz")):
            ArtefactVersionCheck().check([good, wrong], "1.2.0")

    def test_a_wheel_whose_metadata_gives_another_version_is_refused(self, tmp_path: Path) -> None:
        wheel = self._a_wheel(tmp_path, "demo-1.2.0-py3-none-any.whl", "1.1.0")

        with pytest.raises(SEArtefactVersionMismatchError, match=re.escape("demo-1.2.0-py3-none-any.whl")):
            ArtefactVersionCheck().check([wheel], "1.2.0")
