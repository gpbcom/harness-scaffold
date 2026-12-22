from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Dict, Iterator, List

import pytest

from tests.e2e.packaging.install.helpers import (
    SENTINEL,
    powershell,
    run_powershell,
    snapshot,
)
from tests.e2e.packaging.install.stand_in_release import StandInRelease


@pytest.mark.skipif(powershell() is None, reason="PowerShell is not installed.")
@pytest.mark.skipif(sys.platform != "win32", reason="install.ps1 installs on Windows only.")
@pytest.mark.usefixtures("working_binary")
class TestPowershellInstall:
    def _user_path(self, env: Dict[str, str]) -> str:
        result = subprocess.run(
            [
                str(powershell()),
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                "[Environment]::GetEnvironmentVariable('Path','User')",
            ],
            env=env,
            capture_output=True,
            text=True,
            check=False,
            stdin=subprocess.DEVNULL,
            timeout=300,
        )
        return result.stdout.strip()

    def _machine_path(self, env: Dict[str, str]) -> str:
        result = subprocess.run(
            [
                str(powershell()),
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                "[Environment]::GetEnvironmentVariable('Path','Machine')",
            ],
            env=env,
            capture_output=True,
            text=True,
            check=False,
            stdin=subprocess.DEVNULL,
            timeout=300,
        )
        return result.stdout.strip()

    def _set_user_path(self, env: Dict[str, str], value: str) -> None:
        subprocess.run(
            [
                str(powershell()),
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                "[Environment]::SetEnvironmentVariable('Path', $env:SAVED_PATH, 'User')",
            ],
            env={**env, "SAVED_PATH": value},
            capture_output=True,
            text=True,
            check=False,
            stdin=subprocess.DEVNULL,
            timeout=300,
        )

    def _default_dir(self, home: Path) -> Path:
        return home / "AppData" / "Local" / "Programs" / "hscaffold"

    @pytest.fixture
    def user_path_restored(self, environment: Dict[str, str]) -> Iterator[str]:
        saved = self._user_path(environment)
        try:
            yield saved
        finally:
            self._set_user_path(environment, saved)

    def test_the_program_is_unpacked_into_the_default_folder(
        self, environment: Dict[str, str], home: Path, release_version: str
    ) -> None:
        result = run_powershell(environment, home)
        target = self._default_dir(home)
        assert result.returncode == 0, result.stderr
        assert (target / "hscaffold.exe").is_file()
        assert (target / "LICENSE").is_file()
        version = subprocess.run(
            [str(target / "hscaffold.exe"), "--version"], capture_output=True, text=True, check=False, timeout=300
        )
        assert release_version in version.stdout

    def test_the_install_folder_setting_is_honoured(
        self, environment: Dict[str, str], home: Path, tmp_path: Path
    ) -> None:
        target = tmp_path / "chosen"
        environment["HSCAFFOLD_INSTALL_DIR"] = str(target)
        result = run_powershell(environment, home)
        assert result.returncode == 0, result.stderr
        assert (target / "hscaffold.exe").is_file()
        assert not self._default_dir(home).exists()

    def test_an_unrelated_file_in_the_install_folder_is_left_untouched(
        self, environment: Dict[str, str], home: Path, tmp_path: Path
    ) -> None:
        target = tmp_path / "shared-bin"
        target.mkdir()
        unrelated = target / "other-tool.txt"
        unrelated.write_bytes(b"keep me")
        environment["HSCAFFOLD_INSTALL_DIR"] = str(target)
        result = run_powershell(environment, home)
        assert result.returncode == 0, result.stderr
        assert (target / "hscaffold.exe").is_file()
        assert unrelated.read_bytes() == b"keep me"

    def test_a_requested_version_is_downloaded_from_its_tag(
        self,
        environment: Dict[str, str],
        home: Path,
        server: StandInRelease,
        release_version: str,
    ) -> None:
        environment["HSCAFFOLD_VERSION"] = release_version
        result = run_powershell(environment, home)
        assert result.returncode == 0, result.stderr
        paths = [path for path, _ in server.requests]
        assert paths
        assert all(path.startswith(f"/releases/download/v{release_version}/") for path in paths)

    def test_the_output_reports_the_installed_version(
        self, environment: Dict[str, str], home: Path, release_version: str
    ) -> None:
        result = run_powershell(environment, home)
        entry = self._default_dir(home) / "hscaffold.exe"
        assert f"Installed hscaffold {release_version} in {entry}." in result.stdout
        assert release_version in result.stdout.split("Installed hscaffold", 1)[1].split("\n", 1)[1]

    def test_a_second_run_does_nothing(
        self, environment: Dict[str, str], home: Path, temp: Path, server: StandInRelease
    ) -> None:
        first = run_powershell(environment, home)
        assert first.returncode == 0, first.stderr
        target = self._default_dir(home)
        before = snapshot(target)
        server.requests.clear()
        second = run_powershell(environment, home)
        assert second.returncode == 0, second.stderr
        assert "already installed" in second.stdout
        assert "Nothing to do." in second.stdout
        assert server.archive_requests() == []
        assert snapshot(target) == before, "The second run changed the install folder."
        assert not any(child.name.startswith("hscaffold-") for child in temp.iterdir())

    def test_the_path_line_is_printed_when_the_folder_is_not_on_the_path(
        self, environment: Dict[str, str], home: Path
    ) -> None:
        result = run_powershell(environment, home)
        target = self._default_dir(home)
        assert f'$env:Path = "{target};" + $env:Path' in result.stdout

    def test_the_user_path_is_unchanged_without_the_add_to_path_switch(
        self, environment: Dict[str, str], home: Path, user_path_restored: str
    ) -> None:
        result = run_powershell(environment, home)
        assert result.returncode == 0, result.stderr
        assert self._user_path(environment) == user_path_restored

    def test_the_add_to_path_switch_adds_the_folder_once(
        self, environment: Dict[str, str], home: Path, user_path_restored: str
    ) -> None:
        machine = self._machine_path(environment)
        target = str(self._default_dir(home))
        first = run_powershell(environment, home, "-AddToPath")
        second = run_powershell(environment, home, "-AddToPath")
        assert first.returncode == 0, first.stderr
        assert second.returncode == 0, second.stderr
        entries: List[str] = self._user_path(environment).split(";")
        assert entries.count(target) == 1
        assert self._machine_path(environment) == machine

    def test_the_output_has_no_escape_code_and_stdin_is_closed(self, environment: Dict[str, str], home: Path) -> None:
        result = run_powershell(environment, home)
        assert result.returncode == 0, result.stderr
        assert "\x1b" not in result.stdout
        assert "\x1b" not in result.stderr

    def test_no_request_carries_a_credential(
        self, environment: Dict[str, str], home: Path, server: StandInRelease
    ) -> None:
        environment["GITHUB_TOKEN"] = "SENTINEL"
        environment["GH_TOKEN"] = "SENTINEL"
        result = run_powershell(environment, home)
        assert result.returncode == 0, result.stderr
        assert server.requests
        for path, headers in server.requests:
            assert "authorization" not in headers
            assert "SENTINEL" not in path
            assert all("SENTINEL" not in value and SENTINEL not in value for value in headers.values())

    def test_the_temp_folder_is_empty_after_the_run(self, environment: Dict[str, str], home: Path, temp: Path) -> None:
        result = run_powershell(environment, home)
        assert result.returncode == 0, result.stderr
        assert list(temp.iterdir()) == []
