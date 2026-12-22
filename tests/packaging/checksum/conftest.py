from __future__ import annotations

import gzip
import importlib.util
import io
import tarfile
import zipfile
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "packaging" / "checksums" / "sums.py"


def _tar(path: Path, member: str, content: bytes) -> None:
    """Write a tar.gz archive with one member."""
    with (
        path.open(mode="wb") as handle,
        gzip.GzipFile(fileobj=handle, mode="wb") as zipped,
        tarfile.TarFile(fileobj=zipped, mode="w") as archive,
    ):
        info = tarfile.TarInfo(member)
        info.size = len(content)
        archive.addfile(info, io.BytesIO(content))


def _zip(path: Path, member: str, content: bytes) -> None:
    """Write a zip archive with one member."""
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr(member, content)


@pytest.fixture
def release(tmp_path: Path) -> Path:
    """Write a small, real release into a folder and return it."""
    folder = tmp_path / "release"
    folder.mkdir()
    _tar(folder / "hscaffold-1.2.3-linux-x86_64.tar.gz", "hscaffold", b"linux binary")
    _zip(folder / "hscaffold-1.2.3-windows-x86_64.zip", "hscaffold.exe", b"windows binary")
    _zip(folder / "harness_scaffold-1.2.3-py3-none-any.whl", "hscaffold/__init__.py", b"wheel")
    _tar(folder / "harness_scaffold-1.2.3.tar.gz", "harness_scaffold-1.2.3/PKG-INFO", b"sdist")
    return folder


@pytest.fixture
def sums() -> ModuleType:
    """Load packaging/checksums/sums.py by path, as it is never a package."""
    spec = importlib.util.spec_from_file_location("sums", SCRIPT)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
