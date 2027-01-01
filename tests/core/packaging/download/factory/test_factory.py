from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.core.packaging.download.download import PackageDownload
from hscaffold.core.packaging.download.factory.factory import PackageDownloadFactory


class TestPackageDownloadFactory:
    def test_each_call_creates_a_new_download_that_has_not_run(self, tmp_path: Path) -> None:
        url = "http://127.0.0.1:9/engine.whl"
        path = tmp_path / "engine.whl"
        factory = PackageDownloadFactory(url, path, timeout_s=5.0, chunk_size_bytes=1024)

        first = factory.create()
        second = factory.create()

        assert first is not second
        for download in (first, second):
            assert isinstance(download, PackageDownload)
            assert download.url == url
            assert download.path == path
            assert download.timeout_s == 5.0
            assert download.chunk_size_bytes == 1024
            assert download.written_b == 0
            assert download.response is None
