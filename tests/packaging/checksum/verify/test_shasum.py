from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from types import ModuleType
from typing import List

import pytest


@pytest.mark.skipif(shutil.which("shasum") is None, reason="shasum is not installed")
class TestShasum:
    COMMAND: List[str] = ["shasum", "-a", "256", "-c", "SHA256SUMS"]
    NAMES = [
        "harness_scaffold-1.2.3-py3-none-any.whl",
        "harness_scaffold-1.2.3.tar.gz",
        "hscaffold-1.2.3-linux-x86_64.tar.gz",
        "hscaffold-1.2.3-windows-x86_64.zip",
    ]

    def _check(self, release: Path) -> subprocess.CompletedProcess[str]:
        """Run the system tool on the checksum file of the release."""
        return subprocess.run(self.COMMAND, cwd=release, capture_output=True, text=True, check=False, timeout=60)

    def test_an_untouched_release_is_checked_ok_for_every_file(self, sums: ModuleType, release: Path) -> None:
        sums.ChecksumFile(release).write()
        result = self._check(release)
        assert result.returncode == 0
        for name in self.NAMES:
            assert f"{name}: OK" in result.stdout

    @pytest.mark.parametrize("name", NAMES)
    def test_a_changed_byte_fails_and_names_the_file(self, sums: ModuleType, release: Path, name: str) -> None:
        sums.ChecksumFile(release).write()
        target = release / name
        target.write_bytes(target.read_bytes() + b"x")
        result = self._check(release)
        assert result.returncode != 0
        assert f"{name}: FAILED" in result.stdout
