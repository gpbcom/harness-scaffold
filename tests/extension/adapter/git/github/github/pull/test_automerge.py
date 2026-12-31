from __future__ import annotations

# Standard library imports
import asyncio
import json
from typing import Callable, Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from tests.extension.adapter.git.github.github.pull.conftest import HostFactory

REPO = "/api/v3/repos/octo/demo"
Exchange = Dict[str, JsonValue]


class TestGitHubAutomerge:
    def repository(self, allowed: bool, merge_commit: bool = False, squash: bool = True) -> Exchange:
        return {
            "method": "GET",
            "path": REPO,
            "status": 200,
            "body": {
                "allow_auto_merge": allowed,
                "allow_merge_commit": merge_commit,
                "allow_squash_merge": squash,
                "allow_rebase_merge": True,
            },
        }

    def graphql(self, status: int, body: Exchange) -> Exchange:
        return {"method": "POST", "path": "/api/graphql", "status": status, "body": body}

    def graphql_requests(self, requests: List[Exchange]) -> List[Exchange]:
        return [request for request in requests if request["path"] == "/api/graphql"]

    def test_the_mutation_is_sent_with_the_node_id_of_the_pull_request(
        self, host_for: HostFactory, pull_json: Callable[..., Exchange]
    ) -> None:
        exchanges: List[Exchange] = [
            self.repository(True),
            {"method": "GET", "path": f"{REPO}/pulls/7", "status": 200, "body": pull_json()},
            self.graphql(200, {"data": {"enablePullRequestAutoMerge": {"pullRequest": {"number": 7}}}}),
        ]
        adapter, replay = host_for(exchanges)
        assert asyncio.run(adapter.enable_automerge(7)) is None
        sent = self.graphql_requests(replay.requests)
        assert len(sent) == 1
        text = json.dumps(sent[0]["body"])
        assert "enablePullRequestAutoMerge" in text
        assert "PR_node7" in text

    @pytest.mark.parametrize(
        ("merge_commit", "squash", "method"),
        [(True, True, "MERGE"), (False, True, "SQUASH"), (False, False, "REBASE")],
    )
    def test_the_merge_method_follows_what_the_repository_allows(
        self,
        host_for: HostFactory,
        pull_json: Callable[..., Exchange],
        merge_commit: bool,
        squash: bool,
        method: str,
    ) -> None:
        exchanges: List[Exchange] = [
            self.repository(True, merge_commit, squash),
            {"method": "GET", "path": f"{REPO}/pulls/7", "status": 200, "body": pull_json()},
            self.graphql(200, {"data": {"enablePullRequestAutoMerge": {"pullRequest": {"number": 7}}}}),
        ]
        adapter, replay = host_for(exchanges)
        asyncio.run(adapter.enable_automerge(7))
        assert method in json.dumps(self.graphql_requests(replay.requests)[0]["body"])

    def test_a_graphql_error_gives_a_degradation(
        self, host_for: HostFactory, pull_json: Callable[..., Exchange]
    ) -> None:
        exchanges: List[Exchange] = [
            self.repository(True),
            {"method": "GET", "path": f"{REPO}/pulls/7", "status": 200, "body": pull_json()},
            self.graphql(200, {"data": None, "errors": [{"message": "Pull request is in clean status"}]}),
        ]
        adapter, _ = host_for(exchanges)
        result = asyncio.run(adapter.enable_automerge(7))
        assert isinstance(result, Degradation)
        assert result.operation == "enable_automerge"

    def test_without_native_auto_merge_the_label_is_applied_and_the_workflow_named(
        self, host_for: HostFactory, labelling: Callable[..., List[Exchange]]
    ) -> None:
        adapter, replay = host_for([self.repository(False), *labelling()])
        result = asyncio.run(adapter.enable_automerge(7))
        labelled = [r for r in replay.requests if r["method"] == "POST" and r["path"] == f"{REPO}/issues/7/labels"]
        assert isinstance(result, Degradation)
        assert result.operation == "enable_automerge"
        assert "workflow" in result.instead
        assert "auto-merge" in result.reason.lower()
        assert labelled[0]["body"] == {"labels": ["automerge"]}
        assert self.graphql_requests(replay.requests) == []
