from __future__ import annotations

from functools import partial
from pathlib import Path
from typing import Callable, Dict, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from tests.e2e.board.babysit.fake.agent import AgentBuild
from tests.e2e.board.babysit.fake.host import RecordingHost
from tests.e2e.board.babysit.fake.push import BarePush
from tests.e2e.board.babysit.fake.qa import ScriptedQa
from tests.e2e.board.babysit.helpers import (
    FIXES,
    TOKEN,
    ScriptedApproval,
    a_babysit,
    a_classifier,
    a_project,
    babysit,
)
from tests.module.board.watch.watch.fake.classifier import ScriptedClassifier


@pytest.fixture(autouse=True)
def _private_environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    home = tmp_path / "home"
    home.mkdir()
    for name in ("HOME", "USERPROFILE", "APPDATA", "XDG_CONFIG_HOME"):
        monkeypatch.setenv(name, str(home))
    for name in ("HSCAFFOLD_AGENT", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.delenv("all_proxy", raising=False)
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setenv("HSCAFFOLD_GITHUB_TOKEN", TOKEN)
    monkeypatch.setenv("NO_COLOR", "1")
    monkeypatch.setenv("COLUMNS", "10000")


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
def host() -> RecordingHost:
    return RecordingHost()


@pytest.fixture
def classifier(root: Path) -> ScriptedClassifier:
    return a_classifier(root)


@pytest.fixture
def build(root: Path) -> AgentBuild:
    return AgentBuild(root, {ticket: dict(files) for ticket, files in FIXES.items()})


@pytest.fixture
def qa() -> ScriptedQa:
    return ScriptedQa()


@pytest.fixture
def pusher(root: Path, host: RecordingHost) -> BarePush:
    return BarePush(root, host)


@pytest.fixture
def approval() -> ScriptedApproval:
    return ScriptedApproval()


@pytest.fixture
def run(
    root: Path,
    host: RecordingHost,
    classifier: ScriptedClassifier,
    build: AgentBuild,
    qa: ScriptedQa,
    pusher: BarePush,
    approval: ScriptedApproval,
) -> Callable[[], ExitCode]:
    """One scheduled run, on a new command each time as a new process would be."""
    make = partial(a_babysit, root, host, classifier, build, qa, pusher, approval)

    def once() -> ExitCode:
        return babysit(make())

    return once
