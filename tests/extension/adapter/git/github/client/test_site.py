from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable, Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.git.github.client.client import GitHubClient
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.exception import SEGitHostNotFoundError
from tests.contract.git.host.github.replay.server import GitHubReplay


class TestGitHubClientSite:
    @pytest.mark.parametrize(
        ("site", "api", "graphql"),
        [
            (None, "https://api.github.com", "https://api.github.com/graphql"),
            ("https://github.com", "https://api.github.com", "https://api.github.com/graphql"),
            ("https://github.com/", "https://api.github.com", "https://api.github.com/graphql"),
            ("https://ghe.example.com", "https://ghe.example.com/api/v3", "https://ghe.example.com/api/graphql"),
        ],
    )
    def test_the_addresses_follow_the_site(
        self, site: Optional[str], api: str, graphql: str, store: CredentialStore
    ) -> None:
        config = GitConfig.model_validate({"host": "github", "site": site, "repository": "octo/demo"})
        client = GitHubClient(config, store)
        assert client.api_address == api
        assert client.graphql_address == graphql

    def test_a_call_reaches_the_site_under_the_enterprise_path(
        self, connect: Callable[[List[Dict[str, JsonValue]]], Tuple[GitHubClient, GitHubReplay]]
    ) -> None:
        client, server = connect(
            [{"method": "GET", "path": "/api/v3/repos/octo/demo", "status": 200, "body": {"name": "demo"}}]
        )
        assert asyncio.run(client.request("read", "GET", client.repository_path("read"))) == {"name": "demo"}
        assert server.requests[0]["path"] == "/api/v3/repos/octo/demo"
        assert server.unmatched == []

    def test_the_repository_path_is_built_from_the_repository(self, store: CredentialStore) -> None:
        config = GitConfig.model_validate({"host": "github", "repository": "octo/demo"})
        assert GitHubClient(config, store).repository_path("read") == "/repos/octo/demo"

    def test_a_missing_repository_is_not_found_and_names_the_key(self, store: CredentialStore) -> None:
        config = GitConfig.model_validate({"host": "github"})
        with pytest.raises(SEGitHostNotFoundError) as caught:
            GitHubClient(config, store).repository_path("read")
        assert "git.repository" in str(caught.value)
        assert caught.value.adapter_id == "github"
        assert caught.value.operation == "read"
