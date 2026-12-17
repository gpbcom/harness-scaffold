from __future__ import annotations

# Standard library imports
from typing import Callable, Dict, Iterator, List, Tuple

# Third-party imports
import keyring.backends.null
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.git.github.client.client import GitHubClient
from hscaffold.model.core.config.git.config import GitConfig
from tests.contract.git.host.github.replay.server import GitHubReplay

TOKEN = "ghp_recorded0000000000000000000000000000"


@pytest.fixture
def replay() -> Iterator[Callable[[List[Dict[str, JsonValue]]], GitHubReplay]]:
    started: List[GitHubReplay] = []

    def build(exchanges: List[Dict[str, JsonValue]]) -> GitHubReplay:
        server = GitHubReplay(exchanges)
        server.listen()
        started.append(server)
        return server

    yield build
    for server in started:
        server.close()


@pytest.fixture
def git_config_for() -> Callable[[str], GitConfig]:
    def build(address: str) -> GitConfig:
        return GitConfig.model_validate({"host": "github", "site": address, "repository": "octo/demo"})

    return build


@pytest.fixture
def store() -> CredentialStore:
    return CredentialStore(environment={"HSCAFFOLD_GITHUB_TOKEN": TOKEN}, backend=keyring.backends.null.Keyring())


@pytest.fixture
def connect(
    replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
    git_config_for: Callable[[str], GitConfig],
    store: CredentialStore,
) -> Callable[[List[Dict[str, JsonValue]]], Tuple[GitHubClient, GitHubReplay]]:
    def build(exchanges: List[Dict[str, JsonValue]]) -> Tuple[GitHubClient, GitHubReplay]:
        server = replay(exchanges)
        return GitHubClient(git_config_for(server.site), store), server

    return build
