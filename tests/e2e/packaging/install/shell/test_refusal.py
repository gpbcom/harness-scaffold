from __future__ import annotations

import hashlib
import shutil
import stat
import sys
from pathlib import Path
from typing import Dict, List

import pytest

from tests.e2e.packaging.install.helpers import (
    run_shell,
    running_platform,
    snapshot,
    stub_archive,
    tamper,
    write_sums,
)
from tests.e2e.packaging.install.stand_in_release import StandInRelease


def _fake_uname(folder: Path, system: str, machine: str) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    script = folder / "uname"
    script.write_text(
        f'#!/bin/sh\ncase "$1" in\n  -m) echo {machine} ;;\n  *) echo {system} ;;\nesac\n', encoding="utf-8"
    )
    script.chmod(script.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return folder


def _archive_name(release_version: str) -> str:
    return f"hscaffold-{release_version}-{running_platform()}.tar.gz"


@pytest.mark.skipif(sys.platform == "win32", reason="install.sh does not run on Windows.")
@pytest.mark.skipif(shutil.which("sh") is None or shutil.which("tar") is None, reason="sh and tar are required.")
@pytest.mark.skipif(shutil.which("curl") is None and shutil.which("wget") is None, reason="curl or wget is required.")
@pytest.mark.skipif(running_platform() is None, reason="This platform is not supported by the scripts.")
@pytest.mark.usefixtures("working_binary")
class TestShellRefusal:
    def test_a_tampered_archive_is_refused_and_leaves_nothing(
        self, environment: Dict[str, str], home: Path, temp: Path, release: Path, release_version: str
    ) -> None:
        archive = release / f"v{release_version}" / _archive_name(release_version)
        expected = hashlib.sha256(archive.read_bytes()).hexdigest()
        tamper(archive)
        computed = hashlib.sha256(archive.read_bytes()).hexdigest()

        result = run_shell(environment, home)

        assert result.returncode == 1
        assert archive.name in result.stderr
        assert expected in result.stderr
        assert computed in result.stderr
        assert not (home / ".local" / "bin").exists()
        assert not (home / ".local" / "share" / "hscaffold").exists()
        assert list(temp.iterdir()) == []
        share = home / ".local" / "share"
        assert not share.exists() or list(share.iterdir()) == []

    def test_a_tampered_newer_release_changes_nothing(
        self, environment: Dict[str, str], home: Path, release: Path
    ) -> None:
        run_shell(environment, home)
        folders = (home / ".local" / "bin", home / ".local" / "share")
        before = snapshot(*folders)
        newer = release / "v9.9.9"
        archive = stub_archive(newer, "9.9.9", str(running_platform()))
        write_sums(newer)
        tamper(archive)
        environment["HSCAFFOLD_VERSION"] = "9.9.9"

        result = run_shell(environment, home)

        assert result.returncode == 1
        assert snapshot(*folders) == before

    @pytest.mark.parametrize(
        ("system", "machine"), [("FreeBSD", "x86_64"), ("Linux", "riscv64")], ids=["freebsd", "riscv64"]
    )
    def test_an_unsupported_platform_is_refused_before_any_request(
        self,
        environment: Dict[str, str],
        home: Path,
        server: StandInRelease,
        tmp_path: Path,
        system: str,
        machine: str,
    ) -> None:
        fake = _fake_uname(tmp_path / "fake", system, machine)
        environment["PATH"] = f"{fake}:{environment['PATH']}"

        result = run_shell(environment, home)

        assert result.returncode == 1
        assert system in result.stderr or machine in result.stderr
        for word in ("linux", "macos", "x86_64", "arm64"):
            assert word in result.stderr
        assert server.requests == []
        assert list(home.iterdir()) == []

    def test_a_download_url_that_is_not_secure_is_refused_before_any_request(
        self, environment: Dict[str, str], home: Path, server: StandInRelease
    ) -> None:
        environment["HSCAFFOLD_DOWNLOAD_URL"] = "http://example.invalid/releases"

        result = run_shell(environment, home)

        assert result.returncode == 2
        assert result.stderr.strip().endswith(".")
        assert server.requests == []

    def test_a_version_that_is_not_a_version_is_refused(self, environment: Dict[str, str], home: Path) -> None:
        environment["HSCAFFOLD_VERSION"] = "not a version"

        result = run_shell(environment, home)

        assert result.returncode == 2
        assert result.stderr.strip().endswith(".")
        assert list(home.iterdir()) == []

    def test_an_unknown_version_fails_and_writes_nothing(
        self, environment: Dict[str, str], home: Path, temp: Path
    ) -> None:
        environment["HSCAFFOLD_VERSION"] = "9.9.9"

        result = run_shell(environment, home)

        assert result.returncode == 1
        assert list(home.iterdir()) == []
        assert list(temp.iterdir()) == []

    def test_a_release_without_a_line_for_this_platform_fails_and_writes_nothing(
        self, environment: Dict[str, str], home: Path, temp: Path, release: Path, release_version: str
    ) -> None:
        sums = release / f"v{release_version}" / "SHA256SUMS"
        kept: List[str] = [
            line for line in sums.read_text(encoding="utf-8").splitlines() if str(running_platform()) not in line
        ]
        sums.write_text("\n".join(kept) + "\n", encoding="utf-8")

        result = run_shell(environment, home)

        assert result.returncode == 1
        assert str(running_platform()) in result.stderr or _archive_name(release_version) in result.stderr
        assert list(home.iterdir()) == []
        assert list(temp.iterdir()) == []
