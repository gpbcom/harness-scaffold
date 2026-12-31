from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable, Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.git.enums import PullRequestState, ReviewState
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from tests.extension.adapter.git.github.github.pull.conftest import HostFactory

REPO = "/api/v3/repos/octo/demo"
Exchange = Dict[str, JsonValue]


class TestGitHubReview:
    def _reviews(self, states: List[str]) -> Exchange:
        body: List[JsonValue] = [
            {
                "user": {"login": f"reviewer{index}", "type": "User"},
                "state": state,
                "submitted_at": f"2026-01-02T1{index}:00:00Z",
            }
            for index, state in enumerate(states)
        ]
        return {"method": "GET", "path": f"{REPO}/pulls/7/reviews", "status": 200, "body": body, "repeat": True}

    def _read(self, body: Exchange) -> Exchange:
        return {"method": "GET", "path": f"{REPO}/pulls/7", "status": 200, "body": body}

    @pytest.mark.parametrize(
        ("states", "expected"),
        [
            ([], ReviewState.NONE),
            (["APPROVED"], ReviewState.APPROVED),
            (["APPROVED", "CHANGES_REQUESTED"], ReviewState.CHANGES_REQUESTED),
            (["COMMENTED"], ReviewState.NONE),
        ],
    )
    def test_a_read_pull_request_carries_its_review_state(
        self,
        host_for: HostFactory,
        pull_json: Callable[..., Exchange],
        quiet_checks: Callable[..., List[Exchange]],
        states: List[str],
        expected: ReviewState,
    ) -> None:
        exchanges = [self._read(pull_json()), self._reviews(states), *quiet_checks()]
        adapter, replay = host_for(exchanges)
        result = asyncio.run(adapter.get_pull_request(7))
        assert isinstance(result, PullRequest)
        assert result.review_state == expected
        assert replay.unmatched == []

    @pytest.mark.parametrize(("sent", "expected"), [(True, True), (False, False), (None, None)])
    def test_a_read_pull_request_carries_its_head_commit_and_whether_it_can_be_merged(
        self,
        host_for: HostFactory,
        pull_json: Callable[..., Exchange],
        quiet_checks: Callable[..., List[Exchange]],
        sent: Optional[bool],
        expected: Optional[bool],
    ) -> None:
        body = {**pull_json(sha="def456"), "mergeable": sent}
        adapter, replay = host_for([self._read(body), *quiet_checks(sha="def456")])
        result = asyncio.run(adapter.get_pull_request(7))
        assert isinstance(result, PullRequest)
        assert (result.head_commit, result.mergeable) == ("def456", expected)
        assert replay.unmatched == []

    @pytest.mark.parametrize(("extra", "mergeable"), [({"mergeable": False}, False), ({}, None)])
    def test_a_found_pull_request_carries_its_head_commit_and_no_review_state(
        self,
        host_for: HostFactory,
        pull_json: Callable[..., Exchange],
        extra: Exchange,
        mergeable: Optional[bool],
    ) -> None:
        listing: Exchange = {
            "method": "GET",
            "path": f"{REPO}/pulls",
            "status": 200,
            "body": [{**pull_json(), **extra}],
        }
        adapter, replay = host_for([listing])
        result = asyncio.run(adapter.find_pull_request("feature/x"))
        assert isinstance(result, PullRequest)
        assert (result.head_commit, result.mergeable, result.review_state) == ("abc123", mergeable, ReviewState.NONE)
        assert replay.unmatched == []

    def test_listed_pull_requests_carry_their_head_commit_and_no_review_state(
        self, host_for: HostFactory, pull_json: Callable[..., Exchange]
    ) -> None:
        listing: Exchange = {
            "method": "GET",
            "path": f"{REPO}/pulls",
            "status": 200,
            "body": [{**pull_json(), "mergeable": True}],
        }
        adapter, replay = host_for([listing])
        result = asyncio.run(adapter.list_pull_requests(PullRequestState.OPEN))
        assert isinstance(result, list)
        assert [(pull.head_commit, pull.mergeable, pull.review_state) for pull in result] == [
            ("abc123", True, ReviewState.NONE)
        ]
        assert replay.unmatched == []

    def test_an_opened_pull_request_carries_its_head_commit(
        self,
        host_for: HostFactory,
        pull_json: Callable[..., Exchange],
        labelling: Callable[..., List[Exchange]],
    ) -> None:
        exchanges: List[Exchange] = [
            {"method": "GET", "path": f"{REPO}/pulls", "status": 200, "body": []},
            {"method": "POST", "path": f"{REPO}/pulls", "status": 201, "body": {**pull_json(), "mergeable": None}},
        ]
        adapter, replay = host_for(exchanges + labelling())
        result = asyncio.run(adapter.open_pull_request("feature/x", "develop", "A title", "A body"))
        assert isinstance(result, PullRequest)
        assert (result.head_commit, result.mergeable, result.review_state) == ("abc123", None, ReviewState.NONE)
        assert replay.unmatched == []
