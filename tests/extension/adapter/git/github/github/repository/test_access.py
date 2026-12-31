from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import Callable, ClassVar, Dict, List

# Third-party imports
import keyring.backends.null
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.model.extension.adapter.git.access.access import GitAccess
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.enums import GitHostCapability
from hscaffold.model.extension.adapter.git.exception import SEGitHostUnauthorizedError
from tests.contract.git.host.github.replay.server import GitHubReplay


class TestGitHubAccess:
    ME: ClassVar[Dict[str, JsonValue]] = {"login": "octocat", "name": "The Octocat", "type": "User"}

    def test_check_access_returns_the_account_the_scopes_and_the_needed_scopes(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
    ) -> None:
        server = replay([exchange("GET", "/user", headers={"X-OAuth-Scopes": "repo, workflow"}, body=self.ME)])

        access = asyncio.run(adapter(server.site).check_access())

        assert isinstance(access, GitAccess)
        assert access.account.login == "octocat"
        assert access.scopes == ["repo", "workflow"]
        assert access.needed_scopes == ["repo", "workflow"]
        assert server.unmatched == []

    def test_a_fine_grained_token_with_no_scope_header_has_no_scopes(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
    ) -> None:
        server = replay([exchange("GET", "/user", body=self.ME)])

        access = asyncio.run(adapter(server.site).check_access())

        assert isinstance(access, GitAccess)
        assert access.scopes == []

    def test_the_calls_go_to_the_site_under_api_v3_with_the_token(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
        token: str,
    ) -> None:
        server = replay([exchange("GET", "/user", body=self.ME)])

        asyncio.run(adapter(server.site).check_access())

        assert server.requests[0]["method"] == "GET"
        assert server.requests[0]["path"] == "/api/v3/user"
        assert token in str(server.requests[0]["authorization"])

    def test_describe_gives_the_github_id_and_every_capability_pipeline_included(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        adapter: Callable[..., GitHubAdapter],
    ) -> None:
        server = replay([])

        description = adapter(server.site).describe()

        assert description.id == "github"
        assert description.interface_version == "2"
        assert set(description.capabilities) == set(GitHostCapability)
        assert GitHostCapability.PIPELINE in GitHubAdapter.CAPABILITIES
        assert server.requests == []

    def test_the_current_account_is_read_from_the_user(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
    ) -> None:
        server = replay([exchange("GET", "/user", body=self.ME)])

        account = asyncio.run(adapter(server.site).current_account())

        assert isinstance(account, GitAccount)
        assert account.login == "octocat"

    def test_an_account_is_found_by_its_handle(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
    ) -> None:
        server = replay([exchange("GET", "/users/hubot", body={"login": "hubot", "type": "User"})])

        account = asyncio.run(adapter(server.site).find_account("hubot"))

        assert isinstance(account, GitAccount)
        assert account.login == "hubot"

    def test_an_unknown_account_is_none(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
    ) -> None:
        server = replay([exchange("GET", "/users/ghost", status=404, body={"message": "Not Found"})])

        assert asyncio.run(adapter(server.site).find_account("ghost")) is None

    def test_a_missing_token_is_refused_with_the_ways_to_provide_one_and_no_request(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        adapter: Callable[..., GitHubAdapter],
        token: str,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        server = replay([])
        store = CredentialStore(environment={}, backend=keyring.backends.null.Keyring())
        host = adapter(server.site, store=store)

        with caplog.at_level(logging.DEBUG), pytest.raises(SEGitHostUnauthorizedError) as caught:
            asyncio.run(host.check_access())

        text = str(caught.value)
        assert caught.value.adapter_id == "github"
        assert "github" in text
        assert "hscaffold credentials set github" in text
        assert "HSCAFFOLD_GITHUB_TOKEN" in text
        assert token not in text
        assert all(token not in record.getMessage() for record in caplog.records)
        assert server.requests == []

    def test_a_refused_token_is_unauthorised_and_never_quoted(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
        token: str,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        server = replay([exchange("GET", "/user", status=401, body={"message": "Bad credentials"})])
        host = adapter(server.site)

        with caplog.at_level(logging.DEBUG), pytest.raises(SEGitHostUnauthorizedError) as caught:
            asyncio.run(host.check_access())

        text = str(caught.value)
        assert caught.value.adapter_id == "github"
        assert caught.value.operation == "check_access"
        assert "hscaffold credentials set github" in text
        assert "HSCAFFOLD_GITHUB_TOKEN" in text
        assert token not in text
        assert all(token not in record.getMessage() for record in caplog.records)
