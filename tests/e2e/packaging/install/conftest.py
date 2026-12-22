from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import Dict, Iterator

import pytest

from tests.e2e.packaging.install.helpers import (
    POWERSHELL_PLATFORMS,
    SHELL_PLATFORMS,
    STUB_VERSION,
    archive_version,
    frozen_archive,
    running_platform,
    stub_archive,
    write_sums,
)
from tests.e2e.packaging.install.stand_in_release import StandInRelease

REMOVED = ("HSCAFFOLD_", "GITHUB_TOKEN", "GH_TOKEN", "XDG_DATA_HOME", "PROCESSOR_ARCHITEW6432")


@pytest.fixture
def release_version() -> str:
    frozen = frozen_archive()
    return archive_version(frozen) if frozen is not None else STUB_VERSION


@pytest.fixture
def release(tmp_path: Path, release_version: str) -> Path:
    folder = tmp_path / "release"
    tagged = folder / f"v{release_version}"
    tagged.mkdir(parents=True)
    frozen = frozen_archive()
    running = running_platform()
    for target in SHELL_PLATFORMS + POWERSHELL_PLATFORMS:
        if frozen is not None and target == running:
            shutil.copy2(frozen, tagged / frozen.name)
        else:
            stub_archive(tagged, release_version, target)
    write_sums(tagged)
    return folder


@pytest.fixture
def server(release: Path, release_version: str) -> Iterator[StandInRelease]:
    with StandInRelease(release, f"v{release_version}") as running:
        yield running


@pytest.fixture
def home(tmp_path: Path) -> Path:
    folder = tmp_path / "home"
    folder.mkdir()
    return folder


@pytest.fixture
def temp(tmp_path: Path) -> Path:
    folder = tmp_path / "temp"
    folder.mkdir()
    return folder


@pytest.fixture
def environment(home: Path, temp: Path, server: StandInRelease) -> Dict[str, str]:
    env = {key: value for key, value in os.environ.items() if not key.startswith(REMOVED)}
    env.update(
        {
            "HOME": str(home),
            "USERPROFILE": str(home),
            "LOCALAPPDATA": str(home / "AppData" / "Local"),
            "TMPDIR": str(temp),
            "TEMP": str(temp),
            "TMP": str(temp),
            "HSCAFFOLD_DOWNLOAD_URL": server.url,
        }
    )
    return env


@pytest.fixture
def working_binary(release_version: str) -> None:
    if running_platform() is None:
        pytest.skip("This platform is not supported: set HSCAFFOLD_FROZEN_ARCHIVE on a supported machine.")
    if running_platform() in POWERSHELL_PLATFORMS and frozen_archive() is None:
        pytest.skip("Windows needs the frozen archive: set HSCAFFOLD_FROZEN_ARCHIVE.")
