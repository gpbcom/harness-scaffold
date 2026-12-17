from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, Dict, Iterator, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from tests.contract.git.host.github.replay.server import GitHubReplay


@pytest.fixture(autouse=True)
def token(monkeypatch: pytest.MonkeyPatch) -> str:
    value = "ghp_recorded0000000000000000000000000000"
    monkeypatch.setenv("HSCAFFOLD_GITHUB_TOKEN", value)
    return value


@pytest.fixture
def replay() -> Iterator[Callable[[List[Dict[str, JsonValue]]], GitHubReplay]]:
    started: List[GitHubReplay] = []

    def serve(exchanges: List[Dict[str, JsonValue]]) -> GitHubReplay:
        server = GitHubReplay(exchanges)
        server.listen()
        started.append(server)
        return server

    yield serve
    for server in started:
        server.close()


@pytest.fixture
def git_config() -> Callable[[str, Optional[str]], GitConfig]:
    def build(site: str, automerge_label: Optional[str] = None) -> GitConfig:
        data: Dict[str, JsonValue] = {"host": "github", "site": site, "repository": "octo/demo"}
        if automerge_label is not None:
            data["automerge-label"] = automerge_label
        return GitConfig.model_validate(data)

    return build


@pytest.fixture
def adapter(git_config: Callable[[str, Optional[str]], GitConfig]) -> Callable[..., GitHubAdapter]:
    def build(
        site: str,
        caller: GitCaller = GitCaller.AGENT,
        store: Optional[CredentialStore] = None,
        folder: Optional[Path] = None,
        automerge_label: Optional[str] = None,
    ) -> GitHubAdapter:
        config = git_config(site, automerge_label)
        return GitHubAdapter(config, caller, store=store, folder=folder)

    return build


@pytest.fixture
def exchange() -> Callable[..., Dict[str, JsonValue]]:
    def build(
        method: str,
        path: str,
        status: int = 200,
        body: JsonValue = None,
        headers: Optional[Dict[str, JsonValue]] = None,
        query: Optional[Dict[str, JsonValue]] = None,
        repeat: bool = False,
    ) -> Dict[str, JsonValue]:
        item: Dict[str, JsonValue] = {"method": method, "path": f"/api/v3{path}", "status": status}
        if body is not None:
            item["body"] = body
        if headers is not None:
            item["headers"] = headers
        if query is not None:
            item["query"] = query
        if repeat:
            item["repeat"] = True
        return item

    return build


@pytest.fixture
def calls() -> Callable[[GitHubReplay], List[str]]:
    def listed(replay: GitHubReplay) -> List[str]:
        return [f"{item['method']} {str(item['path']).removeprefix('/api/v3')}" for item in replay.requests]

    return listed
