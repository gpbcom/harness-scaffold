from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from types import ModuleType
from typing import List, Optional

import pytest

from tests.packaging.checksum.conftest import ROOT

PWSH: Optional[str] = shutil.which("pwsh")
POWERSHELL: Optional[str] = shutil.which("powershell")


@pytest.mark.skipif(PWSH is None and POWERSHELL is None, reason="no PowerShell is installed")
class TestPowershell:
    SCRIPT = ROOT / "packaging" / "checksums" / "verify.ps1"
    NAMES = [
        "harness_scaffold-1.2.3-py3-none-any.whl",
        "harness_scaffold-1.2.3.tar.gz",
        "hscaffold-1.2.3-linux-x86_64.tar.gz",
        "hscaffold-1.2.3-windows-x86_64.zip",
    ]

    def _verify(self, folder: Path) -> subprocess.CompletedProcess[str]:
        """Run the script of the PowerShell found on the machine, pwsh first."""
        command: List[str]
        if PWSH is not None:
            command = [PWSH, "-NoProfile", "-File", str(self.SCRIPT), "-Folder", str(folder)]
        else:
            assert POWERSHELL is not None
            command = [
                POWERSHELL,
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(self.SCRIPT),
                "-Folder",
                str(folder),
            ]
        return subprocess.run(command, capture_output=True, text=True, check=False, timeout=120)

    def test_an_untouched_release_is_ok_for_every_file(self, sums: ModuleType, release: Path) -> None:
        sums.ChecksumFile(release).write()
        result = self._verify(release)
        assert result.returncode == 0
        for name in self.NAMES:
            assert f"{name}: OK" in result.stdout

    def test_a_changed_byte_returns_one_and_names_the_file(self, sums: ModuleType, release: Path) -> None:
        sums.ChecksumFile(release).write()
        target = release / self.NAMES[0]
        target.write_bytes(target.read_bytes() + b"x")
        result = self._verify(release)
        assert result.returncode == 1
        assert f"{self.NAMES[0]}: FAILED" in result.stdout

    def test_a_deleted_artefact_returns_one(self, sums: ModuleType, release: Path) -> None:
        sums.ChecksumFile(release).write()
        (release / self.NAMES[1]).unlink()
        assert self._verify(release).returncode == 1

    def test_a_folder_without_checksums_returns_two(self, release: Path) -> None:
        assert self._verify(release).returncode == 2
