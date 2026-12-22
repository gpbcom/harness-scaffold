from __future__ import annotations

import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path
from typing import Dict, List

import pytest

from tests.e2e.packaging.install.helpers import SENTINEL, run_shell, running_platform, snapshot
from tests.e2e.packaging.install.stand_in_release import StandInRelease


def _fake_commands(folder: Path, names: List[str], body: str) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    for name in names:
        script = folder / name
        script.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        script.chmod(script.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return folder


@pytest.mark.skipif(sys.platform == "win32", reason="install.sh does not run on Windows.")
@pytest.mark.skipif(shutil.which("sh") is None or shutil.which("tar") is None, reason="sh and tar are required.")
@pytest.mark.skipif(shutil.which("curl") is None and shutil.which("wget") is None, reason="curl or wget is required.")
@pytest.mark.skipif(running_platform() is None, reason="This platform is not supported by the scripts.")
@pytest.mark.usefixtures("working_binary")
class TestShellInstall:
    def test_a_default_install_puts_the_entry_and_the_program_under_home(
        self, environment: Dict[str, str], home: Path, temp: Path, release_version: str
    ) -> None:
        result = run_shell(environment, home)

        entry = home / ".local" / "bin" / "hscaffold"
        program = home / ".local" / "share" / "hscaffold"
        assert result.returncode == 0, result.stderr
        assert entry.is_file()
        assert (program / "hscaffold").is_file()
        assert (program / "LICENSE").is_file()
        assert not any(child.name.startswith("hscaffold-") for child in program.iterdir())
        version = subprocess.run(
            [str(entry), "--version"], capture_output=True, text=True, check=False, stdin=subprocess.DEVNULL
        )
        assert version.returncode == 0
        assert release_version in version.stdout

    def test_the_install_dir_setting_moves_the_entry(
        self, environment: Dict[str, str], home: Path, tmp_path: Path
    ) -> None:
        target = tmp_path / "custom" / "bin"
        environment["HSCAFFOLD_INSTALL_DIR"] = str(target)

        result = run_shell(environment, home)

        assert result.returncode == 0, result.stderr
        assert (target / "hscaffold").is_file()
        assert not (home / ".local" / "bin" / "hscaffold").exists()

    @pytest.mark.parametrize("prefix", ["", "v"])
    def test_a_requested_version_is_downloaded_from_its_own_tag(
        self,
        environment: Dict[str, str],
        home: Path,
        server: StandInRelease,
        release_version: str,
        prefix: str,
    ) -> None:
        environment["HSCAFFOLD_VERSION"] = f"{prefix}{release_version}"

        result = run_shell(environment, home)

        paths = [path for path, _ in server.requests]
        assert result.returncode == 0, result.stderr
        assert paths
        assert all(f"/releases/download/v{release_version}/" in path for path in paths)
        assert not any("latest" in path for path in paths)

    def test_the_run_prints_what_it_installed_and_the_program_version(
        self, environment: Dict[str, str], home: Path, release_version: str
    ) -> None:
        result = run_shell(environment, home)

        entry = home / ".local" / "bin" / "hscaffold"
        assert f"Installed hscaffold {release_version} in {entry}." in result.stdout
        assert release_version in result.stdout.split(f"in {entry}.", 1)[1]

    def test_a_second_run_does_nothing(
        self, environment: Dict[str, str], home: Path, server: StandInRelease, release_version: str
    ) -> None:
        run_shell(environment, home)
        folders = (home / ".local" / "bin", home / ".local" / "share" / "hscaffold")
        before = snapshot(*folders)
        archives = list(server.archive_requests())

        result = run_shell(environment, home)

        assert result.returncode == 0, result.stderr
        assert "already installed" in result.stdout
        assert "Nothing to do." in result.stdout
        assert server.archive_requests() == archives
        assert snapshot(*folders) == before

    def test_a_folder_off_the_path_gets_an_export_line_for_bash(self, environment: Dict[str, str], home: Path) -> None:
        environment["SHELL"] = "/bin/bash"

        result = run_shell(environment, home)

        assert f'export PATH="{home / ".local" / "bin"}:$PATH"' in result.stdout

    def test_a_folder_off_the_path_gets_a_fish_line_for_fish(self, environment: Dict[str, str], home: Path) -> None:
        environment["SHELL"] = "/usr/bin/fish"

        result = run_shell(environment, home)

        assert f"fish_add_path {home / '.local' / 'bin'}" in result.stdout

    @pytest.mark.parametrize("shell", ["/bin/bash", "/usr/bin/fish"])
    def test_a_folder_already_on_the_path_gets_no_path_line(
        self, environment: Dict[str, str], home: Path, shell: str
    ) -> None:
        target = home / ".local" / "bin"
        environment["SHELL"] = shell
        environment["PATH"] = f"{target}{os.pathsep}{environment['PATH']}"

        result = run_shell(environment, home)

        assert result.returncode == 0, result.stderr
        assert "export PATH=" not in result.stdout
        assert "fish_add_path" not in result.stdout

    def test_the_output_has_no_escape_code_and_the_run_reads_no_input(
        self, environment: Dict[str, str], home: Path
    ) -> None:
        result = run_shell(environment, home)

        assert result.returncode == 0, result.stderr
        assert "\x1b" not in result.stdout
        assert "\x1b" not in result.stderr

    def test_a_python_on_the_path_is_never_run(self, environment: Dict[str, str], home: Path, tmp_path: Path) -> None:
        marker = tmp_path / "marker"
        stubs = _fake_commands(tmp_path / "stubs", ["python", "python3"], f'echo run >> "{marker}"\nexit 97')
        environment["PATH"] = f"{stubs}{os.pathsep}{environment['PATH']}"

        result = run_shell(environment, home)

        assert result.returncode == 0, result.stderr
        assert not marker.exists()

    def test_no_token_is_read_or_sent(self, environment: Dict[str, str], home: Path, server: StandInRelease) -> None:
        for name in ("GITHUB_TOKEN", "GH_TOKEN", "HSCAFFOLD_TOKEN"):
            environment[name] = "SENTINEL"
        environment["GITHUB_TOKEN"] = SENTINEL

        result = run_shell(environment, home)

        assert result.returncode == 0, result.stderr
        assert server.requests
        for _, headers in server.requests:
            assert "authorization" not in headers
            assert not any(SENTINEL in value or "SENTINEL" in value for value in headers.values())
        for path in home.rglob("*"):
            if path.is_file():
                content = path.read_bytes()
                assert SENTINEL.encode() not in content
                assert b"SENTINEL" not in content

    def test_the_temp_folder_is_empty_after_the_run(self, environment: Dict[str, str], home: Path, temp: Path) -> None:
        result = run_shell(environment, home)

        assert result.returncode == 0, result.stderr
        assert list(temp.iterdir()) == []
