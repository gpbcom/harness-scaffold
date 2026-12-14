from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, Iterator, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.adapter.git.gitlab.api.client import GitLabApi
from hscaffold.credential.store import CredentialStore
from tests.contract.git.host.gitlab.recorded.server import RecordedGitLab
from tests.credential.keyring.stand_in_keyring import StandInKeyring

TOKEN = "glpat-recorded-token"
CASSETTES = Path(__file__).parent / "cassette"


@pytest.fixture
def store() -> CredentialStore:
    return CredentialStore(environment={"HSCAFFOLD_GITLAB_TOKEN": TOKEN}, backend=StandInKeyring())


@pytest.fixture
def serve() -> Iterator[Callable[[str], RecordedGitLab]]:
    started: List[RecordedGitLab] = []

    def build(cassette: str) -> RecordedGitLab:
        server = RecordedGitLab(CASSETTES / f"{cassette}.yaml")
        server.start()
        started.append(server)
        return server

    yield build
    for server in started:
        server.stop()


@pytest.fixture
def recorded(serve: Callable[[str], RecordedGitLab]) -> RecordedGitLab:
    return serve("client")


@pytest.fixture
def failing(serve: Callable[[str], RecordedGitLab]) -> RecordedGitLab:
    return serve("failure")


@pytest.fixture
def api(recorded: RecordedGitLab, store: CredentialStore) -> GitLabApi:
    return GitLabApi(recorded.url, "hscaffold/demo", store)


@pytest.fixture
def failing_api(failing: RecordedGitLab, store: CredentialStore) -> GitLabApi:
    return GitLabApi(failing.url, "hscaffold/demo", store)
