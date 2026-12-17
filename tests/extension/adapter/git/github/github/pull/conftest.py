from __future__ import annotations

# Standard library imports
from typing import Callable, Dict, Iterator, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from tests.contract.git.host.github.replay.server import GitHubReplay

Exchange = Dict[str, JsonValue]
HostFactory = Callable[..., Tuple[GitHubAdapter, GitHubReplay]]


@pytest.fixture(autouse=True)
def github_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HSCAFFOLD_GITHUB_TOKEN", "ghp_recorded0000000000000000000000000000")


@pytest.fixture
def host_for() -> Iterator[HostFactory]:
    replays: List[GitHubReplay] = []

    def build(
        exchanges: List[Exchange],
        caller: GitCaller = GitCaller.PERSON,
        label: Optional[str] = None,
    ) -> Tuple[GitHubAdapter, GitHubReplay]:
        replay = GitHubReplay(exchanges)
        replay.listen()
        replays.append(replay)
        data: Dict[str, JsonValue] = {"host": "github", "site": replay.site, "repository": "octo/demo"}
        if label is not None:
            data["automerge-label"] = label
        return GitHubAdapter(GitConfig.model_validate(data), caller), replay

    yield build
    for replay in replays:
        replay.close()


@pytest.fixture
def pull_json() -> Callable[..., Dict[str, JsonValue]]:
    def build(
        number: int = 7,
        head: str = "feature/x",
        base: str = "develop",
        labels: Tuple[str, ...] = (),
        draft: bool = False,
        state: str = "open",
        merged: bool = False,
        sha: str = "abc123",
    ) -> Dict[str, JsonValue]:
        return {
            "number": number,
            "node_id": f"PR_node{number}",
            "html_url": f"https://github.com/octo/demo/pull/{number}",
            "state": state,
            "draft": draft,
            "merged_at": "2026-01-02T10:00:00Z" if merged else None,
            "head": {"ref": head, "sha": sha, "label": f"octo:{head}"},
            "base": {"ref": base},
            "labels": [{"name": name} for name in labels],
        }

    return build


@pytest.fixture
def quiet_checks() -> Callable[..., List[Exchange]]:
    def build(sha: str = "abc123", numbers: Tuple[int, ...] = (7,)) -> List[Exchange]:
        base = "/api/v3/repos/octo/demo"
        exchanges: List[Exchange] = [
            {
                "method": "GET",
                "path": f"{base}/commits/{sha}/check-runs",
                "status": 200,
                "body": {"total_count": 0, "check_runs": []},
                "repeat": True,
            },
            {
                "method": "GET",
                "path": f"{base}/commits/{sha}/status",
                "status": 200,
                "body": {"state": "pending", "statuses": []},
                "repeat": True,
            },
        ]
        for number in numbers:
            exchanges.append(
                {"method": "GET", "path": f"{base}/pulls/{number}/reviews", "status": 200, "body": [], "repeat": True}
            )
        return exchanges

    return build


@pytest.fixture
def labelling() -> Callable[..., List[Exchange]]:
    def build(number: int = 7, label: str = "automerge", scopes: str = "repo, workflow") -> List[Exchange]:
        base = "/api/v3/repos/octo/demo"
        return [
            {"method": "GET", "path": f"{base}/labels/{label}", "status": 200, "body": {"name": label}, "repeat": True},
            {"method": "GET", "path": f"{base}/pulls/{number}/files", "status": 200, "body": [], "repeat": True},
            {
                "method": "GET",
                "path": "/api/v3/user",
                "status": 200,
                "headers": {"X-OAuth-Scopes": scopes},
                "body": {"login": "octocat", "type": "User"},
                "repeat": True,
            },
            {
                "method": "POST",
                "path": f"{base}/issues/{number}/labels",
                "status": 200,
                "body": [{"name": label}],
                "repeat": True,
            },
        ]

    return build
