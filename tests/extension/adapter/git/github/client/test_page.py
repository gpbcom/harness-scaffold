from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable, Dict, List, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.github.client.client import GitHubClient
from tests.contract.git.host.github.replay.server import GitHubReplay

Connect = Callable[[List[Dict[str, JsonValue]]], Tuple[GitHubClient, GitHubReplay]]
PATH = "/api/v3/repos/octo/demo/pulls"


class TestGitHubClientPages:
    def test_the_pages_are_followed_and_concatenated(self, connect: Connect) -> None:
        client, server = connect(
            [
                {
                    "method": "GET",
                    "path": PATH,
                    "query": {"per_page": "100", "state": "open"},
                    "status": 200,
                    "headers": {"Link": f'<{{site}}{PATH}?state=open&per_page=100&page=2>; rel="next"'},
                    "body": [{"number": 1}, {"number": 2}],
                },
                {
                    "method": "GET",
                    "path": PATH,
                    "query": {"page": "2"},
                    "status": 200,
                    "body": [{"number": 3}],
                },
            ]
        )
        result = asyncio.run(client.pages("list-pulls", "/repos/octo/demo/pulls", {"state": "open"}))
        assert result == [{"number": 1}, {"number": 2}, {"number": 3}]
        assert server.requests[0]["query"] == {"state": "open", "per_page": "100"}
        assert len(server.requests) == 2
        assert server.unmatched == []

    def test_a_single_page_is_returned_as_it_is(self, connect: Connect) -> None:
        client, server = connect([{"method": "GET", "path": PATH, "status": 200, "body": [{"number": 1}]}])
        assert asyncio.run(client.pages("list-pulls", "/repos/octo/demo/pulls")) == [{"number": 1}]
        assert server.requests[0]["query"] == {"per_page": "100"}

    def test_an_empty_body_is_none(self, connect: Connect) -> None:
        client, _ = connect([{"method": "DELETE", "path": PATH, "status": 204}])
        assert asyncio.run(client.request("delete", "DELETE", "/repos/octo/demo/pulls")) is None
