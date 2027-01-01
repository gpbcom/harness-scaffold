from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Iterator
from urllib.error import HTTPError, URLError

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.packaging.download.download import PackageDownload
from tests.packaging.marketplace.wheel.stand_in_server import StandInServer


class TestPackageDownload:
    NAME = "engine-1.0.0-py3-none-any.whl"
    CONTENT = bytes(range(256)) * 40
    TIMEOUT_S = 10.0
    CHUNK_SIZE_B = 1000

    @pytest.fixture
    def server(self) -> Iterator[StandInServer]:
        server = StandInServer(self.NAME, self.CONTENT)
        yield server
        server.close()

    def _download(self, url: str, path: Path) -> PackageDownload:
        return PackageDownload(url, path, self.TIMEOUT_S, self.CHUNK_SIZE_B)

    def test_the_file_is_written_whole_to_the_path(self, tmp_path: Path, server: StandInServer) -> None:
        path = tmp_path / self.NAME
        download = self._download(server.url, path)

        asyncio.run(download.execute())

        assert path.read_bytes() == self.CONTENT
        assert download.written_b == len(self.CONTENT)
        assert server.paths == [f"/{self.NAME}"]

    def test_an_address_the_server_does_not_serve_is_refused(self, tmp_path: Path, server: StandInServer) -> None:
        download = self._download(f"{server.url}.missing", tmp_path / self.NAME)

        with pytest.raises(HTTPError):
            asyncio.run(download.execute())

    def test_an_address_where_nothing_listens_is_reported(self, tmp_path: Path) -> None:
        stopped = StandInServer(self.NAME, self.CONTENT)
        stopped.close()
        download = self._download(stopped.url, tmp_path / self.NAME)

        with pytest.raises(URLError):
            asyncio.run(download.execute())

    def test_a_download_can_be_closed_before_it_is_initialised(self, tmp_path: Path, server: StandInServer) -> None:
        download = self._download(server.url, tmp_path / self.NAME)

        asyncio.run(download.close())

        assert download.response is None
        assert server.paths == []

    def test_nothing_is_written_before_the_download_runs(self, tmp_path: Path, server: StandInServer) -> None:
        path = tmp_path / self.NAME
        download = self._download(server.url, path)

        async def initialised_only() -> None:
            try:
                await download.initialize()
            finally:
                await download.close()

        asyncio.run(initialised_only())

        assert not path.exists()
        assert download.written_b == 0
