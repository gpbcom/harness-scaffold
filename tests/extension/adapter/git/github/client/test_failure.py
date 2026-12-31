from __future__ import annotations

# Standard library imports
import asyncio
import socket
from typing import Callable, Dict, List, Optional, Tuple, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.git.github.client.client import GitHubClient
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEGitHostNotFoundError,
    SEGitHostRateLimitedError,
    SEGitHostRefusedError,
    SEGitHostUnreachableError,
)
from tests.contract.git.host.github.replay.server import GitHubReplay

Connect = Callable[[List[Dict[str, JsonValue]]], Tuple[GitHubClient, GitHubReplay]]
PATH = "/api/v3/repos/octo/demo/pulls"


def an_exchange(status: int, body: JsonValue = None, headers: Optional[Dict[str, str]] = None) -> Dict[str, JsonValue]:
    exchange: Dict[str, JsonValue] = {"method": "GET", "path": PATH, "status": status}
    if body is not None:
        exchange["body"] = body
    if headers:
        exchange["headers"] = dict(headers)
    return exchange


class TestGitHubClientFailure:
    @pytest.mark.parametrize(
        ("status", "error"),
        [
            (404, SEGitHostNotFoundError),
            (403, SEGitHostRefusedError),
            (409, SEGitHostRefusedError),
            (422, SEGitHostRefusedError),
            (500, SEGitHostUnreachableError),
            (503, SEGitHostUnreachableError),
        ],
    )
    def test_a_status_gives_its_error(self, connect: Connect, status: int, error: Type[SEGitHostError]) -> None:
        client, _ = connect([an_exchange(status, {"message": "Nope"})])
        with pytest.raises(error) as caught:
            asyncio.run(client.request("list-pulls", "GET", "/repos/octo/demo/pulls"))
        assert caught.value.adapter_id == "github"
        assert caught.value.operation == "list-pulls"

    def test_a_404_names_the_method_and_the_path(self, connect: Connect) -> None:
        client, _ = connect([an_exchange(404, {"message": "Not Found"})])
        with pytest.raises(SEGitHostNotFoundError) as caught:
            asyncio.run(client.request("list-pulls", "GET", "/repos/octo/demo/pulls"))
        assert "GET" in str(caught.value)
        assert "/repos/octo/demo/pulls" in str(caught.value)

    def test_a_422_quotes_the_message_and_the_first_error(self, connect: Connect) -> None:
        body: JsonValue = {
            "message": "Validation Failed",
            "errors": [{"message": "A pull request already exists."}, {"message": "Second."}],
        }
        client, _ = connect([an_exchange(422, body)])
        with pytest.raises(SEGitHostRefusedError) as caught:
            asyncio.run(client.request("open-pull", "GET", "/repos/octo/demo/pulls"))
        assert "Validation Failed" in str(caught.value)
        assert "A pull request already exists." in str(caught.value)
        assert "Second." not in str(caught.value)

    def test_a_closed_port_is_unreachable(
        self, git_config_for: Callable[[str], GitConfig], store: CredentialStore
    ) -> None:
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        client = GitHubClient(git_config_for(f"http://127.0.0.1:{port}"), store)
        with pytest.raises(SEGitHostUnreachableError) as caught:
            asyncio.run(client.request("list-pulls", "GET", "/repos/octo/demo/pulls"))
        assert caught.value.adapter_id == "github"
        assert caught.value.operation == "list-pulls"
        assert f"127.0.0.1:{port}" in str(caught.value)

    @pytest.mark.parametrize(
        "headers",
        [
            {"Retry-After": "0"},
            {"X-RateLimit-Remaining": "0", "Retry-After": "0"},
        ],
    )
    @pytest.mark.parametrize("status", [429, 403])
    def test_a_rate_limit_is_retried_and_then_succeeds(
        self, connect: Connect, status: int, headers: Dict[str, str]
    ) -> None:
        client, server = connect(
            [an_exchange(status, {"message": "Rate limited"}, headers), an_exchange(200, [{"number": 1}])]
        )
        assert asyncio.run(client.request("list-pulls", "GET", "/repos/octo/demo/pulls")) == [{"number": 1}]
        assert len(server.requests) == 2

    @pytest.mark.parametrize("status", [429, 403])
    def test_a_rate_limit_that_lasts_is_rate_limited_after_the_retries(self, connect: Connect, status: int) -> None:
        exchange = an_exchange(status, {"message": "Rate limited"}, {"X-RateLimit-Remaining": "0", "Retry-After": "0"})
        exchange["repeat"] = True
        client, server = connect([exchange])
        with pytest.raises(SEGitHostRateLimitedError) as caught:
            asyncio.run(client.request("list-pulls", "GET", "/repos/octo/demo/pulls"))
        assert caught.value.adapter_id == "github"
        assert caught.value.operation == "list-pulls"
        assert len(server.requests) == GitHubClient.RETRIES_MAX + 1
