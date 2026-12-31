from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from tests.module.board.watch.watch.fake.classifier import ScriptedClassifier
from tests.module.board.watch.watch.fake.host import WatchHost
from tests.module.board.watch.watch.fake.sink import RecordingSink
from tests.module.board.watch.watch.helpers import a_project


@pytest.fixture(autouse=True)
def _private_environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    home = tmp_path / "home"
    home.mkdir()
    for name in ("HOME", "USERPROFILE", "APPDATA", "XDG_CONFIG_HOME"):
        monkeypatch.setenv(name, str(home))
    monkeypatch.setenv("NO_COLOR", "1")
    monkeypatch.setenv("COLUMNS", "10000")


@pytest.fixture
def token() -> str:
    return "ghp_SampleTokenThatNoFileMayHold0123456789"


@pytest.fixture
def project(tmp_path: Path) -> Tuple[Path, Dict[str, str]]:
    return a_project(tmp_path)


@pytest.fixture
def root(project: Tuple[Path, Dict[str, str]]) -> Path:
    return project[0]


@pytest.fixture
def heads(project: Tuple[Path, Dict[str, str]]) -> Dict[str, str]:
    return project[1]


@pytest.fixture
def host() -> WatchHost:
    return WatchHost()


@pytest.fixture
def sink() -> RecordingSink:
    return RecordingSink()


@pytest.fixture
def classifier(root: Path) -> ScriptedClassifier:
    return ScriptedClassifier(HarnessConfigFile().load(root / "harness.yaml"), root)
