from __future__ import annotations

# Standard library imports
import asyncio
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from tests.extension.adapter.git.github.github.pull.conftest import HostFactory

REPO = "/api/v3/repos/octo/demo"
Exchange = Dict[str, JsonValue]


class TestGitHubLabels:
    def person_exchanges(self, files: List[str], headers: Dict[str, JsonValue]) -> List[Exchange]:
        return [
            {
                "method": "GET",
                "path": f"{REPO}/pulls/7/files",
                "status": 200,
                "body": [{"filename": name} for name in files],
                "repeat": True,
            },
            {
                "method": "GET",
                "path": "/api/v3/user",
                "status": 200,
                "headers": headers,
                "body": {"login": "octocat", "type": "User"},
                "repeat": True,
            },
            {"method": "GET", "path": f"{REPO}/labels/needs-person", "status": 404, "body": {"message": "Not Found"}},
            {"method": "POST", "path": f"{REPO}/labels", "status": 201, "body": {"name": "needs-person"}},
            {"method": "POST", "path": f"{REPO}/issues/7/labels", "status": 200, "body": [], "repeat": True},
            {"method": "POST", "path": f"{REPO}/issues/7/comments", "status": 201, "body": {"id": 1}},
            {"method": "GET", "path": f"{REPO}/labels/automerge", "status": 200, "body": {}, "repeat": True},
        ]

    def posted(self, requests: List[Exchange], path: str) -> List[Exchange]:
        return [r for r in requests if r["method"] == "POST" and r["path"] == REPO + path]

    @pytest.mark.parametrize("headers", [{"X-OAuth-Scopes": "repo"}, {}])
    def test_ci_files_with_a_token_that_cannot_merge_them_go_to_a_person(
        self, host_for: HostFactory, headers: Dict[str, JsonValue]
    ) -> None:
        adapter, replay = host_for(self.person_exchanges([".github/workflows/ci.yml", "README.md"], headers))
        result = asyncio.run(adapter.label_pull_request(7, "automerge"))
        assert isinstance(result, Degradation)
        assert result.operation == "label_pull_request"
        assert [r["body"] for r in self.posted(replay.requests, "/issues/7/labels")] == [{"labels": ["needs-person"]}]
        comment = self.posted(replay.requests, "/issues/7/comments")[0]["body"]
        assert isinstance(comment, dict)
        assert "workflow" in str(comment["body"]).lower()

    def test_the_label_for_a_person_is_created_with_its_colour(self, host_for: HostFactory) -> None:
        adapter, replay = host_for(self.person_exchanges([".github/workflows/ci.yml"], {"X-OAuth-Scopes": "repo"}))
        asyncio.run(adapter.label_pull_request(7, "automerge"))
        assert self.posted(replay.requests, "/labels")[0]["body"] == {"name": "needs-person", "color": "d93f0b"}

    def test_a_token_with_the_workflow_scope_gets_the_automerge_label(self, host_for: HostFactory) -> None:
        exchanges = self.person_exchanges([".github/workflows/ci.yml"], {"X-OAuth-Scopes": "repo, workflow"})
        adapter, replay = host_for(exchanges)
        assert asyncio.run(adapter.label_pull_request(7, "automerge")) is None
        assert [r["body"] for r in self.posted(replay.requests, "/issues/7/labels")] == [{"labels": ["automerge"]}]
        assert self.posted(replay.requests, "/issues/7/comments") == []

    def test_a_pull_request_without_ci_files_gets_the_automerge_label(self, host_for: HostFactory) -> None:
        adapter, replay = host_for(self.person_exchanges(["src/a.py"], {"X-OAuth-Scopes": "repo"}))
        assert asyncio.run(adapter.label_pull_request(7, "automerge")) is None
        assert [r["body"] for r in self.posted(replay.requests, "/issues/7/labels")] == [{"labels": ["automerge"]}]

    def test_any_other_label_is_applied_directly(self, host_for: HostFactory) -> None:
        adapter, replay = host_for(self.person_exchanges([".github/workflows/ci.yml"], {"X-OAuth-Scopes": "repo"}))
        assert asyncio.run(adapter.label_pull_request(7, "bug")) is None
        assert [r["body"] for r in self.posted(replay.requests, "/issues/7/labels")] == [{"labels": ["bug"]}]

    def test_a_missing_label_is_created(self, host_for: HostFactory) -> None:
        exchanges: List[Exchange] = [
            {"method": "GET", "path": f"{REPO}/labels/bug", "status": 404, "body": {"message": "Not Found"}},
            {"method": "POST", "path": f"{REPO}/labels", "status": 201, "body": {"name": "bug"}},
        ]
        adapter, replay = host_for(exchanges)
        assert asyncio.run(adapter.ensure_label("bug", "ff0000")) is None
        assert self.posted(replay.requests, "/labels")[0]["body"] == {"name": "bug", "color": "ff0000"}

    def test_an_existing_label_is_left_alone(self, host_for: HostFactory) -> None:
        exchanges: List[Exchange] = [
            {"method": "GET", "path": f"{REPO}/labels/bug", "status": 200, "body": {"name": "bug"}}
        ]
        adapter, replay = host_for(exchanges)
        assert asyncio.run(adapter.ensure_label("bug", "ff0000")) is None
        assert [r["method"] for r in replay.requests] == ["GET"]
