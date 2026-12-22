from __future__ import annotations

import gzip
import io
import tarfile
import zipfile
from pathlib import Path
from typing import Callable, Dict, List, Tuple

import pytest


def _tar_bytes(members: List[Tuple[str, bytes]]) -> bytes:
    """Build a gzip tar archive in memory from member names and contents."""
    buffer = io.BytesIO()
    with (
        gzip.GzipFile(fileobj=buffer, mode="wb") as compressed,
        tarfile.TarFile(fileobj=compressed, mode="w") as archive,
    ):
        for name, data in members:
            info = tarfile.TarInfo(name)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


@pytest.fixture
def clean_release(tmp_path: Path) -> Path:
    """Write a release folder whose artefacts hold ordinary text and code only."""
    folder = tmp_path / "release"
    folder.mkdir()
    text = b"Harness-Scaffold release notes.\nprint('hello')\n"
    (folder / "hscaffold-1.2.3-linux-x86_64.tar.gz").write_bytes(_tar_bytes([("hscaffold/README.txt", text)]))
    with zipfile.ZipFile(folder / "hscaffold-1.2.3-windows-x86_64.zip", "w") as archive:
        archive.writestr("hscaffold/README.txt", text)
    with zipfile.ZipFile(folder / "harness_scaffold-1.2.3-py3-none-any.whl", "w") as archive:
        archive.writestr("hscaffold/module.py", text)
    (folder / "harness_scaffold-1.2.3.tar.gz").write_bytes(_tar_bytes([("harness_scaffold-1.2.3/module.py", text)]))
    (folder / "SHA256SUMS").write_text(
        f"{'a' * 64}  hscaffold-1.2.3-linux-x86_64.tar.gz\n{'b' * 64}  hscaffold-1.2.3-windows-x86_64.zip\n",
        encoding="utf-8",
    )
    return folder


@pytest.fixture
def values() -> Dict[str, str]:
    """Return one planted value per kind, each built at run time so no source line holds a whole token."""
    return {
        "private-key": "-----BEGIN " + "RSA PRIVATE" + " KEY-----\n" + "A" * 64 + "\n",
        "github-token": "gh" + "p_" + "A" * 36,
        "gitlab-token": "gl" + "pat-" + "a" * 24,
        "aws-key": "AK" + "IA" + "A" * 16,
        "api-key": "s" + "k-" + "a" * 24,
        "pypi-token": "py" + "pi-" + "AgEIcHlwaS5vcmc" + "A" * 60,
    }


@pytest.fixture
def plant(clean_release: Path) -> Callable[[str, str], None]:
    """Return a function that plants a value in one member of a chosen file of the clean release."""

    def _plant(file_name: str, value: str) -> None:
        """Add the value, in a line of text, to the file or to a new member of the archive."""
        path = clean_release / file_name
        data = ("token = " + value + "\n").encode("utf-8")
        if file_name.endswith((".zip", ".whl")):
            with zipfile.ZipFile(path, "a") as archive:
                archive.writestr("planted/config.txt", data)
        elif file_name.endswith(".tar.gz"):
            members = []
            raw = io.BytesIO(path.read_bytes())
            with gzip.GzipFile(fileobj=raw) as compressed, tarfile.TarFile(fileobj=compressed) as archive:
                for member in archive.getmembers():
                    stream = archive.extractfile(member)
                    if stream is not None:
                        members.append((member.name, stream.read()))
            members.append(("planted/config.txt", data))
            path.write_bytes(_tar_bytes(members))
        else:
            path.write_bytes(path.read_bytes() + data)

    return _plant
