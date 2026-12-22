from __future__ import annotations

import hashlib
import sys
from pathlib import Path
from typing import Dict

import pytest

from tests.e2e.packaging.install.helpers import (
    POWERSHELL_PLATFORMS,
    powershell,
    run_powershell,
    snapshot,
    tamper,
)
from tests.e2e.packaging.install.stand_in_release import StandInRelease


@pytest.mark.skipif(powershell() is None, reason="PowerShell is not installed.")
class TestPowershellRefusal:
    @pytest.mark.skipif(sys.platform == "win32", reason="Only a system other than Windows is refused.")
    def test_a_system_other_than_windows_is_refused(
        self, environment: Dict[str, str], home: Path, server: StandInRelease
    ) -> None:
        result = run_powershell(environment, home)
        assert result.returncode == 1
        assert "install.sh" in result.stderr
        assert POWERSHELL_PLATFORMS[0] in result.stderr
        assert any(name in result.stderr for name in ("Linux", "Darwin", "macOS", "Unix"))
        assert server.requests == []

    @pytest.mark.skipif(sys.platform != "win32", reason="The architecture is read on Windows only.")
    def test_an_arm_machine_is_refused_without_writing_anything(
        self, environment: Dict[str, str], home: Path, temp: Path, server: StandInRelease
    ) -> None:
        environment["PROCESSOR_ARCHITECTURE"] = "ARM64"
        before = snapshot(home, temp)
        result = run_powershell(environment, home)
        assert result.returncode == 1
        assert "ARM64" in result.stderr
        assert "windows-x86_64" in result.stderr
        assert server.requests == []
        assert snapshot(home, temp) == before

    @pytest.mark.skipif(sys.platform != "win32", reason="The archive is a zip for Windows only.")
    def test_a_tampered_archive_is_refused_and_nothing_is_installed(
        self,
        environment: Dict[str, str],
        home: Path,
        temp: Path,
        release: Path,
        release_version: str,
    ) -> None:
        tagged = release / f"v{release_version}"
        archive = next(tagged.glob("*windows-x86_64.zip"))
        lines = (tagged / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
        expected = next(line.split()[0] for line in lines if archive.name in line)
        tamper(archive)
        computed = hashlib.sha256(archive.read_bytes()).hexdigest()
        before = snapshot(home)
        result = run_powershell(environment, home)
        assert result.returncode == 1
        assert archive.name in result.stderr
        assert expected.lower() in result.stderr.lower()
        assert computed.lower() in result.stderr.lower()
        assert snapshot(home) == before
        assert list(temp.iterdir()) == []

    @pytest.mark.parametrize(
        ("name", "value"),
        [
            ("HSCAFFOLD_DOWNLOAD_URL", "http://example.invalid/releases"),
            ("HSCAFFOLD_VERSION", "not a version"),
        ],
    )
    def test_an_invalid_setting_is_refused_before_any_request(
        self,
        environment: Dict[str, str],
        home: Path,
        server: StandInRelease,
        name: str,
        value: str,
    ) -> None:
        environment[name] = value
        result = run_powershell(environment, home)
        if sys.platform == "win32":
            assert result.returncode == 2
        else:
            assert result.returncode != 0
        assert server.requests == []
