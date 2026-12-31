from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import Callable, Dict, List, Tuple

# Third-party imports
import keyring.backends.null
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.git.github.client.client import GitHubClient
from hscaffold.model.extension.adapter.git.exception import SEGitHostUnauthorizedError
from tests.contract.git.host.github.replay.server import GitHubReplay
from tests.extension.adapter.git.github.client.conftest import TOKEN

Connect = Callable[[List[Dict[str, JsonValue]]], Tuple[GitHubClient, GitHubReplay]]


class TestGitHubClientToken:
    def test_the_authorization_header_is_a_bearer_token_from_the_store(self, connect: Connect) -> None:
        client, server = connect([{"method": "GET", "path": "/api/v3/user", "status": 200, "body": {}}])
        asyncio.run(client.request("read", "GET", "/user"))
        assert server.requests[0]["authorization"] == f"Bearer {TOKEN}"

    def test_a_missing_token_is_unauthorized_and_says_how_to_set_it(self, connect: Connect) -> None:
        client, _ = connect([{"method": "GET", "path": "/api/v3/user", "status": 200, "body": {}}])
        client.store = CredentialStore(environment={}, backend=keyring.backends.null.Keyring())
        with pytest.raises(SEGitHostUnauthorizedError) as caught:
            asyncio.run(client.request("read", "GET", "/user"))
        text = str(caught.value)
        assert "github" in text
        assert "hscaffold credentials set github" in text
        assert "HSCAFFOLD_GITHUB_TOKEN" in text

    def test_a_401_is_unauthorized(self, connect: Connect) -> None:
        client, _ = connect(
            [{"method": "GET", "path": "/api/v3/user", "status": 401, "body": {"message": "Bad credentials"}}]
        )
        with pytest.raises(SEGitHostUnauthorizedError) as caught:
            asyncio.run(client.request("read", "GET", "/user"))
        assert caught.value.adapter_id == "github"
        assert caught.value.operation == "read"

    def test_the_token_is_never_logged_nor_in_an_error(
        self, connect: Connect, caplog: pytest.LogCaptureFixture
    ) -> None:
        client, _ = connect(
            [
                {"method": "GET", "path": "/api/v3/user", "status": 200, "body": {}},
                {"method": "GET", "path": "/api/v3/user", "status": 401, "body": {"message": "Bad credentials"}},
            ]
        )
        caplog.set_level(logging.DEBUG)
        asyncio.run(client.request("read", "GET", "/user"))
        with pytest.raises(SEGitHostUnauthorizedError) as caught:
            asyncio.run(client.request("read", "GET", "/user"))
        assert TOKEN not in str(caught.value)
        assert all(TOKEN not in record.getMessage() for record in caplog.records)
        assert all(TOKEN not in str(record.args) for record in caplog.records)

    def test_the_user_returns_the_scopes_of_the_header(self, connect: Connect) -> None:
        client, _ = connect(
            [
                {
                    "method": "GET",
                    "path": "/api/v3/user",
                    "status": 200,
                    "headers": {"X-OAuth-Scopes": "repo, workflow ,read:org"},
                    "body": {"login": "octo"},
                }
            ]
        )
        body, scopes = asyncio.run(client.user("read"))
        assert body == {"login": "octo"}
        assert scopes == ["repo", "workflow", "read:org"]

    def test_the_user_has_no_scopes_without_the_header(self, connect: Connect) -> None:
        client, _ = connect([{"method": "GET", "path": "/api/v3/user", "status": 200, "body": {"login": "octo"}}])
        _, scopes = asyncio.run(client.user("read"))
        assert scopes == []
