from __future__ import annotations

import asyncio
import hashlib
from pathlib import Path
from typing import Optional

import pytest

from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.module.board.release.artefact.record.record import ReleaseArtefactRecord
from hscaffold.module.board.release.publish.index.folder.folder import FolderIndex
from hscaffold.module.board.release.publish.index.index import ArtefactIndex
from tests.core.runnable.executor.stand_in_executor import StandInExecutor


class TestFolderIndex:
    VERSION = "1.2.0"
    FILE = "demo-1.2.0.whl"
    CONTENT = b"the content of the published wheel"

    def _record(self, publish_to: Optional[str], file: Optional[str] = None) -> ReleaseArtefactRecord:
        return ReleaseArtefactRecord(
            name="core",
            kind=ArtefactKind.PACKAGE,
            file=file or self.FILE,
            sha256="0" * 64,
            publish_to=publish_to,
        )

    def _published(self, folder: Path) -> str:
        folder.mkdir(parents=True, exist_ok=True)
        (folder / self.FILE).write_bytes(self.CONTENT)
        return hashlib.sha256(self.CONTENT).hexdigest()

    def test_it_is_an_artefact_index(self, tmp_path: Path) -> None:
        assert isinstance(FolderIndex(tmp_path), ArtefactIndex)

    @pytest.mark.parametrize("publish_to", ["index", "dist/index", "./index", "/srv/index", "file:///srv/index"])
    def test_a_folder_or_a_file_address_is_handled(self, tmp_path: Path, publish_to: str) -> None:
        assert FolderIndex(tmp_path).handles(publish_to) is True

    @pytest.mark.parametrize(
        "publish_to",
        [
            "http://index.example.org/simple",
            "https://index.example.org/simple",
            "HTTPS://index.example.org/simple",
            "ssh://host/srv/index",
            "s3://bucket/index",
        ],
    )
    def test_an_address_of_another_scheme_is_not_handled(self, tmp_path: Path, publish_to: str) -> None:
        assert FolderIndex(tmp_path).handles(publish_to) is False

    def test_a_relative_folder_is_read_from_the_root(self, tmp_path: Path) -> None:
        checksum = self._published(tmp_path / "index")

        found = asyncio.run(FolderIndex(tmp_path).sha256(self._record("index"), self.VERSION))

        assert found == checksum

    def test_an_absolute_folder_is_read_as_it_is(self, tmp_path: Path) -> None:
        checksum = self._published(tmp_path / "index")

        found = asyncio.run(FolderIndex(tmp_path / "root").sha256(self._record(str(tmp_path / "index")), self.VERSION))

        assert found == checksum

    def test_a_file_address_is_read(self, tmp_path: Path) -> None:
        checksum = self._published(tmp_path / "index")
        address = (tmp_path / "index").as_uri()

        found = asyncio.run(FolderIndex(tmp_path / "root").sha256(self._record(address), self.VERSION))

        assert found == checksum

    def test_only_the_last_part_of_the_file_is_looked_up(self, tmp_path: Path) -> None:
        checksum = self._published(tmp_path / "index")
        record = self._record("index", file=f"core/dist/{self.FILE}")

        found = asyncio.run(FolderIndex(tmp_path).sha256(record, self.VERSION))

        assert found == checksum

    @pytest.mark.parametrize("publish_to", ["index", "missing"], ids=["absent-file", "absent-folder"])
    def test_an_absent_file_has_no_checksum(self, tmp_path: Path, publish_to: str) -> None:
        (tmp_path / "index").mkdir()

        assert asyncio.run(FolderIndex(tmp_path).sha256(self._record(publish_to), self.VERSION)) is None

    @pytest.mark.parametrize(
        "publish_to", [None, "https://index.example.org/simple"], ids=["not-published", "not-handled"]
    )
    def test_a_record_the_index_does_not_hold_has_no_checksum(self, tmp_path: Path, publish_to: Optional[str]) -> None:
        self._published(tmp_path)

        assert asyncio.run(FolderIndex(tmp_path).sha256(self._record(publish_to), self.VERSION)) is None

    def test_the_published_file_is_read_with_no_thread(self, tmp_path: Path) -> None:
        checksum = self._published(tmp_path / "index")
        index = FolderIndex(tmp_path)
        executor = StandInExecutor()

        async def read_with_no_thread() -> None:
            executor.install()
            looked_up = index.sha256(self._record("index"), self.VERSION)
            (found,) = await asyncio.gather(looked_up, return_exceptions=True)
            assert executor.refused == []
            assert found == checksum

        asyncio.run(read_with_no_thread())
