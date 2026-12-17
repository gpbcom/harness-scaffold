from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Callable, Iterator, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from tests.contract.git.host.gitlab.recorded.server import RecordedGitLab


@pytest.fixture(autouse=True)
def token(monkeypatch: pytest.MonkeyPatch) -> str:
    value = "glpat-recorded-token"
    monkeypatch.setenv("HSCAFFOLD_GITLAB_TOKEN", value)
    return value


@pytest.fixture
def project() -> str:
    return "/api/v4/projects/hscaffold%2Fdemo"


@pytest.fixture
def serve() -> Iterator[Callable[[str], RecordedGitLab]]:
    started: List[RecordedGitLab] = []

    def start(name: str) -> RecordedGitLab:
        server = RecordedGitLab(Path(__file__).resolve().parent / "cassette" / f"{name}.yaml")
        server.start()
        started.append(server)
        return server

    yield start
    for server in started:
        server.stop()


@pytest.fixture
def adapter() -> Callable[..., GitLabAdapter]:
    def build(server: RecordedGitLab, caller: GitCaller = GitCaller.AGENT) -> GitLabAdapter:
        config = GitConfig.model_validate({"host": "gitlab", "site": server.url, "repository": "hscaffold/demo"})
        return GitLabAdapter(config, caller)

    return build


@pytest.fixture
def paths() -> Callable[[RecordedGitLab], List[str]]:
    def listed(server: RecordedGitLab) -> List[str]:
        return [entry.split("?")[0] for entry in server.received]

    return listed


@pytest.fixture
def sent() -> Callable[[RecordedGitLab], List[JsonValue]]:
    def parsed(server: RecordedGitLab) -> List[JsonValue]:
        found: List[JsonValue] = []
        for body in [entry for entry in server.bodies if entry]:
            found.append(json.loads(body) if isinstance(body, (str, bytes)) else body)
        return found

    return parsed
