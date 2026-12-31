from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable, Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.github.client.client import GitHubClient
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError
from tests.contract.git.host.github.replay.server import GitHubReplay

Connect = Callable[[List[Dict[str, JsonValue]]], Tuple[GitHubClient, GitHubReplay]]
QUERY = "query($owner: String!) { repository(owner: $owner) { id } }"


class TestGitHubClientGraphql:
    def test_the_query_is_posted_and_the_data_returned(self, connect: Connect) -> None:
        client, server = connect(
            [{"method": "POST", "path": "/api/graphql", "status": 200, "body": {"data": {"repository": {"id": "R1"}}}}]
        )
        assert asyncio.run(client.graphql("read", QUERY, {"owner": "octo"})) == {"repository": {"id": "R1"}}
        assert server.requests[0]["method"] == "POST"
        assert server.requests[0]["path"] == "/api/graphql"
        assert server.requests[0]["body"] == {"query": QUERY, "variables": {"owner": "octo"}}

    def test_errors_are_refused_and_quote_the_first_message(self, connect: Connect) -> None:
        client, _ = connect(
            [
                {
                    "method": "POST",
                    "path": "/api/graphql",
                    "status": 200,
                    "body": {"data": None, "errors": [{"message": "Could not resolve."}, {"message": "Other."}]},
                }
            ]
        )
        with pytest.raises(SEGitHostRefusedError) as caught:
            asyncio.run(client.graphql("read", QUERY, {"owner": "octo"}))
        assert "Could not resolve." in str(caught.value)
        assert caught.value.adapter_id == "github"
        assert caught.value.operation == "read"
